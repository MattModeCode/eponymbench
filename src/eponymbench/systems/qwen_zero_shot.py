"""Qwen3-4B with a prompt and no training: what the fine-tuned version started from."""

import re
from difflib import SequenceMatcher

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .. import load_config
from . import Span
from ._token_classifier import best_device

PROMPT = """Copy the clinical note below exactly, but put [[ and ]] around every mention of a \
person's name. Names of diseases are not person names, even when a disease is named after a \
person, so leave those unmarked. Output only the copied note.

Example note: Mr. Lopez was seen by Dr. Chen. He has Parkinson disease.
Example output: Mr. [[Lopez]] was seen by Dr. [[Chen]]. He has Parkinson disease.

Note:
"""


def marked_spans(text, reply):
    """Find the words marked in the model's copy at their positions in the original note."""
    copied, marked, inside = [], [], False
    for token in re.findall(r"\[\[|\]\]|\w+", reply):
        if token in ("[[", "]]"):
            inside = token == "[["
        else:
            copied.append(token)
            marked.append(inside)
    words = list(re.finditer(r"\w+", text))
    blocks = SequenceMatcher(None, [w.group() for w in words], copied, autojunk=False)
    return [
        Span(words[a + i].start(), words[a + i].end(), "NAME", 1.0)
        for a, b, size in blocks.get_matching_blocks()
        for i in range(size)
        if marked[b + i]
    ]


def load():
    spec = load_config()["models"]["qwen_lora"]
    tokenizer = AutoTokenizer.from_pretrained(spec["name"], revision=spec["revision"])
    device = best_device()
    dtype = torch.float16 if device == "cuda" else torch.bfloat16  # T4 cards have no bfloat16
    model = AutoModelForCausalLM.from_pretrained(
        spec["name"], revision=spec["revision"], dtype=dtype, device_map={"": device}
    ).eval()

    @torch.inference_mode()
    def predict(text):
        batch = tokenizer.apply_chat_template(
            [{"role": "user", "content": PROMPT + text}],
            add_generation_prompt=True,
            enable_thinking=False,
            return_tensors="pt",
            return_dict=True,
        ).to(device)
        longest = max(600, batch["input_ids"].shape[1] * 4 // 3)  # room to copy a long note
        # the reply is mostly a copy of the note, so guessing ahead from the prompt is much faster
        # and, with greedy decoding, gives the same text
        output = model.generate(
            **batch, do_sample=False, max_new_tokens=longest, prompt_lookup_num_tokens=10,
            temperature=None, top_p=None, top_k=None,
        )  # fmt: skip
        reply = tokenizer.decode(output[0, batch["input_ids"].shape[1] :], skip_special_tokens=True)
        return marked_spans(text, reply)

    return predict

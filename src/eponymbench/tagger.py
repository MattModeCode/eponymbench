"""A language model or encoder with a token head that labels each word OTHER, NAME or CLINICAL."""

import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer, BitsAndBytesConfig

from . import ROOT
from .systems import Span
from .systems._token_classifier import best_device, word_spans

LABELS = ["OTHER", "NAME", "CLINICAL"]
CHECKPOINTS = ROOT / "checkpoints"


def load_base(spec):
    tokenizer = AutoTokenizer.from_pretrained(spec["name"], revision=spec["revision"])
    device, options = best_device(), {"dtype": torch.float32}
    if spec["four_bit"]:
        # T4 cards have no bfloat16 hardware
        native_bf16 = device == "mps" or torch.cuda.is_bf16_supported(including_emulation=False)
        dtype = torch.bfloat16 if native_bf16 else torch.float16
        options = dict(
            dtype=dtype,
            quantization_config=BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=dtype,
                llm_int8_skip_modules=["score"],
            ),
        )
    model = AutoModelForTokenClassification.from_pretrained(
        spec["name"],
        revision=spec["revision"],
        num_labels=len(LABELS),
        ignore_mismatched_sizes=True,  # the encoder ships with a head for its own labels
        device_map={"": device},
        **options,
    )
    return tokenizer, model


def encode(tokenizer, text, repeat_input):
    """Return input ids, the index where the labelled copy starts, and that copy's offsets."""
    if not repeat_input:
        enc = tokenizer(text, return_offsets_mapping=True)
        return enc["input_ids"], 0, enc["offset_mapping"]
    enc = tokenizer(text, return_offsets_mapping=True, add_special_tokens=False)
    first = tokenizer(text + "\n\n", add_special_tokens=False)["input_ids"]
    return first + enc["input_ids"], len(first), enc["offset_mapping"]


def make_predict(tokenizer, model, spec):
    model.eval()

    @torch.inference_mode()
    def predict(text) -> list[Span]:
        ids, start, offsets = encode(tokenizer, text, spec["repeat_input"])
        logits = model(input_ids=torch.tensor([ids], device=model.device)).logits[0, start:]
        name = logits.float().softmax(-1)[:, LABELS.index("NAME")].tolist()
        return word_spans(text, offsets, [(1 - p, p) for p in name], {0: "O", 1: "NAME"})

    return predict


def load_tuned(key):
    from peft import PeftModel

    from . import load_config

    spec = load_config()["models"][key]
    adapter = CHECKPOINTS / key / "final"
    if not adapter.exists():
        raise SystemExit(
            f"No weights in {adapter}. Train them:\nuv run python -m eponymbench.train {key}\n"
            "or download them:\nuv run hf download MattModeCode/eponymbench-adapters "
            f"--include '{key}/final/*' --local-dir checkpoints"
        )
    tokenizer, model = load_base(spec)
    return make_predict(tokenizer, PeftModel.from_pretrained(model, adapter), spec)

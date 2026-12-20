"""Shared inference for Hugging Face token classifiers."""

import re

import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer

from .. import load_config
from . import Span

FLOOR = 0.001  # below this a word is dropped from the output, to keep prediction files small


def best_device():
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def word_spans(text, offsets, probabilities, id2label, outside="O"):
    """Merge subword probabilities into whole words, so a surname is never half redacted."""
    out = outside_id = next(i for i, label in id2label.items() if label == outside)
    spans = []
    for word in re.finditer(r"\w+", text):
        rows = [
            p
            for (start, end), p in zip(offsets, probabilities, strict=True)
            if start < word.end() and end > word.start()
        ]
        if not rows:
            continue
        row = min(rows, key=lambda p: p[out])
        score = 1 - row[out]
        if score >= FLOOR:
            label = max((i for i in id2label if i != outside_id), key=lambda i: row[i])
            spans.append(Span(word.start(), word.end(), id2label[label], round(score, 4)))
    return spans


def in_pieces(tokenizer, predict, limit=500):
    """Let an encoder that reads 512 tokens handle longer notes, cut at a sentence or line end."""

    def whole(text):
        spans, start = [], 0
        while True:
            rest = text[start:]
            offsets = tokenizer(rest, return_offsets_mapping=True, add_special_tokens=False)
            offsets = offsets["offset_mapping"]
            if len(offsets) > limit:
                room = rest[: offsets[limit][0]]
                cuts = [m.end() for m in re.finditer(r"[.?!]\s+|\n+", room)]
                cuts = cuts or [m.end() for m in re.finditer(r"\s+", room)] or [len(room)]
                rest = rest[: cuts[-1]]
            spans += [s._replace(start=s.start + start, end=s.end + start) for s in predict(rest)]
            start += len(rest)
            if start >= len(text):
                return spans

    return whole


def load_token_classifier(key):
    spec = load_config()["models"][key]
    tokenizer = AutoTokenizer.from_pretrained(spec["name"], revision=spec["revision"])
    model = AutoModelForTokenClassification.from_pretrained(
        spec["name"], revision=spec["revision"], dtype=torch.float32
    )
    model = model.to(best_device()).eval()

    @torch.inference_mode()
    def predict(text):
        batch = tokenizer(text, return_offsets_mapping=True, return_tensors="pt")
        offsets = batch.pop("offset_mapping")[0].tolist()
        logits = model(**batch.to(model.device)).logits[0]
        return word_spans(text, offsets, logits.softmax(-1).tolist(), model.config.id2label)

    return in_pieces(tokenizer, predict)

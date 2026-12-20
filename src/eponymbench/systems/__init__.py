"""Systems under test. To add one, add a module here with `load()` returning `predict`.

`predict(text)` returns a list of Span. Any label counts as a redaction, because a de-identifier
removes the text whatever it calls it. `score` is the confidence that the text should go, so the
scorer can sweep the threshold; a system without confidences returns 1.0.
"""

from importlib import import_module
from typing import NamedTuple


class Span(NamedTuple):
    start: int
    end: int
    label: str
    score: float


def load(name):
    return import_module(f"{__name__}.{name}").load()

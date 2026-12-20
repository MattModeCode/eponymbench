"""Mitigation: hand back a redacted eponym when the words around it say it is a condition.

The lexicon comes from MeSH, not from the benchmark's own list. The cues look only inside the
sentence, and no cue means the redaction stands, because a leak is worse than a lost diagnosis.
"""

import re
from functools import cache

from .generate import SOURCES
from .systems import Span

HEADS = (
    "disease|syndrome|disorder|palsy|lymphoma|sarcoma|carcinoma|tumou?r|cyst|neuroma|chorea|"
    "thyroiditis|phenomenon|o?esophagus|diverticulum|fracture|encephalopathy|contracture|"
    "dystrophy|ana?emia|arteritis|psychosis|sign|crisis|ulcer|angina|ataxia|anomaly"
)
CONDITION_AFTER = re.compile(rf"(?:'s|’s|'|’)?(?:\s+cell)?\s+(?:{HEADS})\b", re.I)
CONDITION_BEFORE = re.compile(
    r"(?:\b(?:history of|h/o|hx(?: of)?|known|suspected|possible|probable|diagnosed with|"
    r"diagnosis(?: of)?:?|pmh[^.\n]*|impression:?|r/o|rule out|exclude|for)\s+|\?)$",
    re.I,
)
PERSON_BEFORE = re.compile(
    r"\b(?:mr|mrs|ms|miss|mx|dr|prof|professor|doctor|nurse|patient|name|signed|by|cc)\b"
    r"[.:]?\s+(?:[A-Z][\w.-]*\s+)?$",
    re.I,
)
PERSON_AFTER = re.compile(r",\s*(?:[A-Z][a-z]+\b|MD|RN|NP|PA|DO)")


@cache
def _eponym_pattern():
    words = (SOURCES / "mesh_eponym_lexicon.txt").read_text().split()
    return re.compile(rf"\b(?:{'|'.join(words)})\b", re.I)


def condition_spans(text):
    """Character ranges where a lexicon word reads as a condition."""
    ranges = []
    for m in _eponym_pattern().finditer(text):
        before, after = text[: m.start()], text[m.end() :]
        head = CONDITION_AFTER.match(after)
        if head:
            ranges.append((m.start(), m.end() + head.end()))
        elif PERSON_BEFORE.search(before) or PERSON_AFTER.match(after):
            continue
        elif CONDITION_BEFORE.search(before):
            ranges.append((m.start(), m.end()))
    return ranges


def with_lexicon(predict):
    """Wrap a system so that its redactions skip every range that reads as a condition."""

    def filtered(text):
        spans = predict(text)
        for start, end in condition_spans(text):
            kept = []
            for s in spans:
                if s.end <= start or s.start >= end:
                    kept.append(s)
                    continue
                if s.start < start:
                    kept.append(Span(s.start, start, s.label, s.score))
                if s.end > end:
                    kept.append(Span(end, s.end, s.label, s.score))
            spans = kept
        return spans

    return filtered

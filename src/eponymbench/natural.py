"""Parse the marked-up free-form notes into the same schema as the generated ones."""

import re

from .generate import SOURCES, load_eponyms, token_labels

MARK = re.compile(r"\[([NCP]):([^\]]+)\]")
LABEL = {"N": "NAME", "C": "CLINICAL", "P": "NAME"}


def parse_natural():
    eponyms = {e["eponym"].lower(): e for e in load_eponyms()}
    raw = (SOURCES / "natural.txt").read_text(encoding="utf-8")
    body = "\n".join(line for line in raw.splitlines() if not line.startswith("#"))
    notes = []
    for i, chunk in enumerate(re.split(r"\n-{4,}\n", body.strip())):
        text, spans, targets, last = "", [], set(), 0
        for m in MARK.finditer(chunk):
            text += chunk[last : m.start()]
            kind, surface = m.groups()
            word = surface
            if kind != "P":  # gold covers the eponym itself, not "'s", "'" or a bare plural "s"
                lengths = range(len(surface), 0, -1)
                word = next(surface[:n] for n in lengths if surface[:n].lower() in eponyms)
                targets.add(word.lower())
            spans.append(dict(start=len(text), end=len(text) + len(word), text=word,
                              label=LABEL[kind], target=kind != "P"))  # fmt: skip
            text += surface
            last = m.end()
        text += chunk[last:]
        assert len(targets) == 1, f"natural note {i}: expected one target eponym, got {targets}"
        row = eponyms[targets.pop()]
        roles = {s["label"] for s in spans if s["target"]}
        role = "both" if len(roles) == 2 else "name" if roles == {"NAME"} else "disease"
        tokens, labels = token_labels(text, spans)
        notes.append(
            dict(
                id=f"nat-{i:02d}",
                split="natural",
                context="natural",
                role=role,
                template=None,
                template_held_out=True,
                pair=None,
                eponym=row["eponym"],
                stratum=row["stratum"],
                also=row["also"],
                seed=None,
                text=text,
                spans=spans,
                tokens=tokens,
                labels=labels,
            )
        )
    return notes

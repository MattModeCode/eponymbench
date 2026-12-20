"""Version 2 rates and pass marks. The marks were fixed in data/v2/PROTOCOL.md before training."""

import re
from collections import defaultdict
from functools import cache

from .. import load_config, score
from ..cli import PREDICTIONS as VERSION_1
from ..generate import read_jsonl
from ..score import LEAK, OVER, failed, rate, redaction_score
from .data import PREDICTIONS, gold, load_set
from .generate import KINDS, REMOVE

AT = load_config()["default_threshold"]
MAX_LEAK = load_config()["max_leak"]
MARKS = dict(names_generated=0.01, names_ecream=0.03, terms=0.05, identifiers=0.05)
ENOUGH = 30  # an identifier type with fewer examples is reported but not judged

notes_of = cache(gold)


def collect(notes, predictions):
    """One row per labelled identifier and per medical term under test."""
    rows = []
    for note in notes:
        spans = predictions[note["id"]]
        for m in note["spans"]:
            if m["label"] == "IGNORE" or (m["label"] == "CLINICAL" and not m["target"]):
                continue
            hit = [s for s in spans if s[0] < m["end"] and s[1] > m["start"]]
            rows.append(dict(
                kind=OVER if m["label"] == "CLINICAL" else LEAK, label=m["label"],
                clash=note["kind"], target=m["target"], context=note["context"], role=note["role"],
                held_out=note["held_out"], pair=note["pair"], surname=note["surname"],
                note=note["id"], start=m["start"], end=m["end"], score=redaction_score(m, hit),
            ))  # fmt: skip
    return rows


def wrongly_removed(notes, predictions, at):
    """Share of ordinary words, outside every label, that a system removes."""
    removed = total = 0
    for note in notes:
        spans = [s for s in predictions[note["id"]] if s[3] >= at]
        for w in re.finditer(r"\w+", note["text"]):
            if any(s["start"] < w.end() and w.start() < s["end"] for s in note["spans"]):
                continue
            total += 1
            removed += any(s[0] < w.end() and w.start() < s[1] for s in spans)
    return removed / total


def pairs_solved(rows, at):
    """Same opening sentence, once about a person and once about a term: both handled correctly."""
    pairs = defaultdict(list)
    for r in rows:
        if r["context"] == "pair" and r["target"] and r["role"] != "control":
            pairs[r["pair"]].append(not failed(r, at))
    return sum(all(v) for v in pairs.values()) / len(pairs)


def read(system, part):
    path = PREDICTIONS / system / f"{part}.jsonl"
    return {r["id"]: r["spans"] for r in read_jsonl(path)} if path.exists() else None


def version_1_rates(predictions, at=AT):
    rows = score.collect(load_set("version1"), predictions)
    return {
        f"{split} {kind}": rate([r for r in rows if r["split"] == split and r["kind"] == kind], at)
        for split in ("test", "natural") for kind in (LEAK, OVER)
    }  # fmt: skip


def version_1_mean(key):
    """What version 1 scored on its own test set: the mean of its five training runs."""
    files = [VERSION_1 / f"{key}.jsonl", *sorted((VERSION_1 / "replicates").glob(f"{key}-*.jsonl"))]
    runs = [version_1_rates({r["id"]: r["spans"] for r in read_jsonl(f)}) for f in files]
    return {k: sum(r[k] for r in runs) / len(runs) for k in runs[0]}


def measure(system, at=AT):
    """Every version 2 number for one system or one training run, at one threshold."""
    out = {}
    for part in ("generated", "case", "ecream"):
        predictions = read(system, part)
        if predictions is None:
            continue
        rows = collect(notes_of(part), predictions)
        for label in REMOVE:
            group = [r for r in rows if r["label"] == label]
            if group:
                out[part, label] = rate(group, at)
        terms = [r for r in rows if r["kind"] == OVER]
        out[part, "terms"] = rate(terms, at)
        out[part, "words"] = wrongly_removed(notes_of(part), predictions, at)
        if part == "ecream":
            continue
        people = [r for r in rows if r["label"] == "NAME" and r["target"]]
        for name, control in (("clash names", False), ("ordinary names", True)):
            out[part, name] = rate([r for r in people if (r["role"] == "control") == control], at)
        if part == "generated":
            out[part, "pairs"] = pairs_solved(rows, at)
            for clash in dict.fromkeys(KINDS.values()):
                out[part, clash] = rate([r for r in terms if r["clash"] == clash], at)
            for name, held in (("new sentences", True), ("known sentences", False)):
                # anatomy has no known sentences, so it stays out of this comparison
                group = [r for r in terms if r["held_out"] == held and r["clash"] != "anatomy"]
                out[part, name] = rate(group, at)
    if (predictions := read(system, "version1")) is not None:
        out |= {("version1", k): v for k, v in version_1_rates(predictions, at).items()}
    return out


def validation_threshold(system):
    """Version 1's rule: least over-scrubbing on validation, with at most 1% of names leaked."""
    predictions = read(system, "validation")
    rows = collect(notes_of("validation"), predictions)
    rows = [r for r in rows if r["label"] in ("NAME", "CLINICAL")]
    return score.choose_threshold(rows, MAX_LEAK)


@cache
def counts(part):
    rows = collect(notes_of(part), defaultdict(list))
    return {k: sum(r["label"] == k for r in rows) for k in (*REMOVE, "CLINICAL")}


def pass_marks(mean, version_1):
    """(mark, limit, value, passed) for the average of a model's runs."""
    rows = [
        ("Names left in new generated notes", MARKS["names_generated"], mean["generated", "NAME"]),
        ("Names left in real emergency notes", MARKS["names_ecream"], mean["ecream", "NAME"]),
    ]
    rows += [(f"Medical terms removed: {c}", MARKS["terms"], mean["generated", c])
             for c in dict.fromkeys(KINDS.values())]  # fmt: skip
    for part, where in (("generated", "generated notes"), ("ecream", "real emergency notes")):
        for label in REMOVE[1:]:
            if counts(part)[label] >= ENOUGH:
                limit, value = MARKS["identifiers"], mean[part, label]
                rows.append((f"{label} left in {where}", limit, value))
    rows += [(f"Version 1 {k}, no worse than version 1", version_1[k], mean["version1", k])
             for k in version_1]  # fmt: skip
    return [(name, limit, value, value <= limit + 1e-9) for name, limit, value in rows]

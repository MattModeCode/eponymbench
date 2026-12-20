import hashlib
import json
import re

import pytest

from eponymbench import load_config
from eponymbench.generate import read_jsonl
from eponymbench.score import LEAK, OVER, failed
from eponymbench.systems import Span
from eponymbench.systems._token_classifier import in_pieces
from eponymbench.train import batches
from eponymbench.v2 import patterns
from eponymbench.v2.data import LOCAL, gold, load_set, mask, training_notes
from eponymbench.v2.generate import DATA, build_notes, load_clashes
from eponymbench.v2.score import collect, wrongly_removed

NOTES = {s: read_jsonl(DATA / f"{s}.jsonl") for s in ("train", "validation", "test")}
TRAIN = training_notes() if (LOCAL / "nemotron.jsonl").exists() else NOTES["train"]


def test_notes_regenerate_exactly():
    built = build_notes(load_config()["seed"])
    for split, notes in NOTES.items():
        assert [n for n in built if n["split"] == split] == notes


def test_locked_files_have_not_changed():
    for name, digest in json.loads((DATA / "lock.json").read_text()).items():
        assert hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest, name


def test_spans_match_their_text():
    for n in [*TRAIN, *NOTES["validation"], *NOTES["test"], *gold("case"), *gold("ecream")]:
        assert all(n["text"][s["start"] : s["end"]] == s["text"] for s in n["spans"])
        assert not re.search(r"\{\w+\}", n["text"])


def test_test_surnames_are_never_labelled_in_training():
    clashes = [c for c in load_clashes() if c["kind"] != "word"]
    held_out = {c["surname"].lower() for c in clashes if c["split"] == "test"}
    assert {c["split"] for c in clashes if c["kind"] == "anatomy"} == {"test"}
    for n in [*TRAIN, *NOTES["validation"]]:
        seen = {w.lower() for s in n["spans"] for w in re.findall(r"\w+", s["text"])}
        assert not seen & held_out, (n["id"], seen & held_out)


def test_held_out_patterns_are_not_trained_on():
    trained = {n.get("pattern") for n in TRAIN}
    for name in (
        "PERSON",
        "DISEASE",
        "SIGN",
        "TEST",
        "PROCEDURE",
        "DEVICE",
        "DRUG",
        "WORD",
        "BOTH",
    ):
        seen, held = getattr(patterns, name)
        assert not {p.lstrip("@") for p in held} & trained
        assert not set(seen) & set(held)
    people = {n["text"] for n in NOTES["test"]}
    assert not people & {n["text"] for n in TRAIN}


@pytest.mark.parametrize("remove,leak,over", [(True, 0, 1), (False, 1, 0)])
def test_redact_all_and_redact_nothing(remove, leak, over):
    for part in ("generated", "case", "ecream"):
        notes = gold(part)
        spans = {n["id"]: [(0, len(n["text"]), "X", 1.0)] if remove else [] for n in notes}
        rows = collect(notes, spans)
        assert {failed(r, 0.5) for r in rows if r["kind"] == LEAK} == {bool(leak)}
        assert {failed(r, 0.5) for r in rows if r["kind"] == OVER} == {bool(over)}
        assert wrongly_removed(notes, spans, 0.5) == over


def test_a_gap_inside_an_address_is_not_a_leak():
    note = dict(id="a", kind=None, context=None, role=None, held_out=None, pair=None, surname=None,
                spans=[])  # fmt: skip
    note["spans"] = [dict(start=0, end=7, text="12 Oak-", label="LOCATION", target=False)]
    whole = [(0, 2, "LOCATION", 0.9), (3, 6, "LOCATION", 0.8)]
    assert collect([note], {"a": whole})[0]["score"] == 0.8
    assert collect([note], {"a": whole[:1]})[0]["score"] == 0


def test_masked_answer_keys_give_the_same_rows():
    notes = load_set("generated")[:300]
    spans = {n["id"]: [(0, len(n["text"]) // 2, "X", 0.7)] for n in notes}
    assert collect(notes, spans) == collect([mask(n) for n in notes], spans)


def test_batches_cover_every_note_once_and_repeat():
    lengths = [i % 37 for i in range(403)]
    order = batches(lengths, 4, "s", bucket=True)
    assert order == batches(lengths, 4, "s", bucket=True)
    flat = [i for b in order for i in b]
    assert len(order) == 100 and len(set(flat)) == 400


def test_long_notes_are_read_in_pieces():
    def tokenizer(text, **_):
        return {"offset_mapping": [m.span() for m in re.finditer(r"\S+", text)]}

    seen = []

    def predict(text):
        seen.append(text)
        return [Span(*m.span(), "NAME", 1.0) for m in re.finditer("Graves", text)]

    text = "Seen by Graves today. " * 300
    spans = in_pieces(tokenizer, predict, limit=50)(text)
    assert "".join(seen) == text and max(len(s.split()) for s in seen) <= 50
    assert len(spans) == 300 and {text[s.start : s.end] for s in spans} == {"Graves"}

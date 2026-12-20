import copy
import importlib
import re

import pytest

from eponymbench import ROOT, load_config, score, systems
from eponymbench.cli import BENCHMARK, SPLITS, load_notes
from eponymbench.generate import build_notes, token_labels, write_jsonl
from eponymbench.lexicon import condition_spans, with_lexicon
from eponymbench.natural import parse_natural
from eponymbench.systems import Span
from eponymbench.systems._token_classifier import word_spans
from eponymbench.systems.qwen_zero_shot import marked_spans

NOTES = load_notes()


def rates(predict, notes=NOTES, threshold=0.5):
    rows = score.collect(notes, {n["id"]: predict(n) for n in notes})
    leak = score.rate([r for r in rows if r["kind"] == score.LEAK], threshold)
    return leak, score.rate([r for r in rows if r["kind"] == score.OVER], threshold)


def test_oracle_redact_all_and_redact_nothing():
    def oracle(note):
        return [(s["start"], s["end"], "NAME", 1.0) for s in note["spans"] if s["label"] == "NAME"]

    assert rates(oracle) == (0, 0)
    assert rates(lambda n: [(0, len(n["text"]), "NAME", 1.0)]) == (0, 1)
    assert rates(lambda n: []) == (1, 0)


def test_dataset_regenerates_byte_for_byte(tmp_path):
    notes = build_notes(load_config()) + parse_natural()
    for split in SPLITS:
        write_jsonl(tmp_path / split, [n for n in notes if n["split"] == split])
        assert (tmp_path / split).read_bytes() == (BENCHMARK / f"{split}.jsonl").read_bytes()


def test_another_seed_changes_the_notes():
    other = copy.deepcopy(load_config()) | {"seed": 1}
    assert build_notes(other)[0]["text"] != NOTES[0]["text"]


def test_gold_spans_and_token_labels():
    for n in NOTES:
        for s in n["spans"]:
            assert n["text"][s["start"] : s["end"]] == s["text"]
        assert "{" not in n["text"] and "}" not in n["text"]
        assert (n["tokens"], n["labels"]) == token_labels(n["text"], n["spans"])
        # every written occurrence of the eponym is labelled, so nothing is scored by omission
        written = re.findall(rf"\b{n['eponym']}(?=s?\b)", n["text"], re.I)
        assert len(written) == sum(s["text"].lower() == n["eponym"].lower() for s in n["spans"])


def test_eponyms_and_frames_do_not_cross_splits():
    used = {sp: {n["eponym"] for n in NOTES if n["split"] == sp} for sp in SPLITS}
    assert not used["train"] & used["validation"]
    assert not (used["train"] | used["validation"]) & used["test"]
    assert used["natural"] <= used["test"]
    assert not any(n["template_held_out"] for n in NOTES if n["split"] in ("train", "validation"))


def test_ambiguous_twins_differ_only_after_the_shared_lead():
    twins = {}
    for n in NOTES:
        if n["context"] == "ambiguous" and n["role"] != "control":
            twins.setdefault(n["pair"], {})[n["role"]] = n
    assert len(twins) == 300
    for pair in twins.values():
        name, disease = pair["name"], pair["disease"]
        target = next(s for s in name["spans"] if s["target"])
        assert name["text"][: target["end"] + 1] == disease["text"][: target["end"] + 1]
        assert name["text"].splitlines()[2:] == disease["text"].splitlines()[2:]


def test_partial_overlap_counts_against_the_system_both_ways():
    mention = dict(start=4, end=10, text="Graves")
    half, title_too = [(4, 7, "X", 0.9)], [(0, 10, "X", 0.9)]
    assert score.redaction_score(mention | {"label": "NAME"}, half) == 0  # leaks
    assert score.redaction_score(mention | {"label": "CLINICAL"}, half) == 0.9  # over-scrubbed
    assert score.redaction_score(mention | {"label": "NAME"}, title_too) == 0.9  # "Mr. Graves"


def test_threshold_choice_respects_the_leak_limit():
    def row(kind, value):
        return dict(kind=kind, score=value)

    rows = [row("leak", 0.9), row("leak", 0.6), row("over", 0.7), row("over", 0.2)]
    assert score.choose_threshold(rows, max_leak=0.0) == pytest.approx(0.2)  # just above 0.2
    assert score.rate(rows[2:], score.choose_threshold(rows, max_leak=0.0)) == 0.5
    assert score.choose_threshold(rows, max_leak=0.5) == pytest.approx(0.7)
    assert score.rate(rows[2:], score.choose_threshold(rows, max_leak=0.5)) == 0.0
    assert score.choose_threshold([row("leak", 0.0), row("over", 0.2)], max_leak=0.0) is None


def test_bootstrap_interval_brackets_the_rate():
    rows = [dict(eponym=str(i % 10), kind="over", score=float(i % 10 < 3)) for i in range(100)]
    low, high = score.interval(rows, 0.5, 2000)
    assert low < 0.3 < high


def test_subwords_merge_into_whole_words():
    labels = {0: "O", 1: "PATIENT"}
    probabilities = [[1, 0], [0.9, 0.1], [0.2, 0.8]]
    spans = word_spans("Mr Graves", [(0, 2), (3, 6), (6, 9)], probabilities, labels)
    assert spans == [Span(3, 9, "PATIENT", 0.8)]


@pytest.mark.parametrize(
    "text, kept",
    [
        ("History of Crohn's disease.", "Crohn's disease"),
        ("Impression: ?Crohn. Bloods sent.", "Crohn"),
        ("DIAGNOSIS: GRAVES DISEASE", "GRAVES DISEASE"),
        ("Mr. Graves denies an ulcer.", None),
        ("Referred by Dr. Graves for a cough.", None),
        ("Re: Graves.", None),
    ],
)
def test_lexicon_reads_local_cues(text, kept):
    assert [text[a:b] for a, b in condition_spans(text)] == ([kept] if kept else [])
    redact_all = with_lexicon(lambda t: [Span(0, len(t), "X", 1.0)])
    visible = set(range(len(text))) - {i for s in redact_all(text) for i in range(s.start, s.end)}
    assert "".join(text[i] for i in sorted(visible)) == (kept or "")


def test_a_new_system_is_one_file(tmp_path, monkeypatch):
    (tmp_path / "dummy.py").write_text("def load():\n    return lambda text: []\n")
    monkeypatch.setattr(systems, "__path__", [*systems.__path__, str(tmp_path)])
    importlib.invalidate_caches()
    assert systems.load("dummy")("Mr. Graves") == []


def test_every_result_quoted_in_prose_is_in_the_report():
    reported = {
        v: set(re.findall(r"\d+\.\d+", (ROOT / "reports" / v / "results.md").read_text()))
        for v in ("", "v2")
    }
    second, first = (ROOT / "README.md").read_text().split("## Version 1\n")
    texts = [("", first), ("v2", second)]
    for version, name in (("", "writeup.md"), ("v2", "writeup_v2.md")):
        texts.append((version, (ROOT / "docs" / name).read_text()))
    for version, text in texts:
        quoted = set(re.findall(r"\d+\.\d+(?=%| points)", text))
        assert quoted and not quoted - reported[version], (
            f"{text[:60]}: {quoted - reported[version]}"
        )


def test_marked_copy_maps_back_to_the_original_note():
    text = "Ms. Graves has Graves disease. Seen by Dr. Fox."
    reply = "Ms. [[Graves]] has Graves' disease. Seen by Dr. [[Amy Fox]]."
    assert [(s.start, s.end) for s in marked_spans(text, reply)] == [(4, 10), (43, 46)]

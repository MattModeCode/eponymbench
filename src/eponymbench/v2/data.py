"""Note sets for version 2, and predictions over them.

python -m eponymbench.v2.data                        # write the generated notes
python -m eponymbench.v2.data --gold                 # write the masked answer keys
python -m eponymbench.v2.data --system presidio      # run a version 1 system over the test sets
"""

import argparse
import re

from .. import ROOT, load_config, systems
from ..cli import load_notes, predict_note
from ..generate import read_jsonl, write_jsonl
from .generate import DATA, build_notes

LOCAL = DATA / "local"
PREDICTIONS = ROOT / "predictions" / "v2"
SETS = ["validation", "generated", "case", "ecream", "version1"]


def load_set(name):
    if name == "version1":
        return [n for n in load_notes() if n["split"] in ("test", "natural")]
    files = {
        "validation": [DATA / "validation.jsonl", LOCAL / "case_validation.jsonl"],
        "generated": [DATA / "test.jsonl"],
        "case": [LOCAL / "case_test.jsonl"],
        "ecream": [LOCAL / "ecream.jsonl"],
    }[name]
    return [note for f in files for note in read_jsonl(f)]


def gold(name):
    """The notes to score against. Real text is committed only with every character masked."""
    masked = DATA / "gold" / f"{name}.jsonl"
    return read_jsonl(masked) if masked.exists() else load_set(name)


def mask(note):
    hide = lambda text: re.sub(r"[^\W_]", "x", text)  # noqa: E731
    spans = [s | {"text": hide(s["text"])} for s in note["spans"]]
    return note | {"text": hide(note["text"]), "spans": spans}


def write_gold():
    for name in ("validation", "case", "ecream"):
        write_jsonl(DATA / "gold" / f"{name}.jsonl", [mask(n) for n in load_set(name)])


def training_notes():
    files = (DATA / "train.jsonl", LOCAL / "case_train.jsonl", LOCAL / "nemotron.jsonl")
    return [note for f in files for note in read_jsonl(f)]


def save_predictions(name, predict, sets):
    """Finished sets are kept, so an interrupted run carries on."""
    for part in sets:
        path = PREDICTIONS / name / f"{part}.jsonl"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl(path, [predict_note(n, predict) for n in load_set(part)])
        print(f"{name}: {part} done", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--system", help="module name in eponymbench/systems")
    parser.add_argument("--gold", action="store_true", help="after scripts/build_v2_real.py")
    args = parser.parse_args()
    if args.gold:
        return write_gold()
    if args.system:  # version 1 files already hold these systems' version 1 notes
        save_predictions(args.system, systems.load(args.system), SETS[:-1])
        return
    notes = build_notes(load_config()["seed"])
    for split in ("train", "validation", "test"):
        part = [n for n in notes if n["split"] == split]
        write_jsonl(DATA / f"{split}.jsonl", part)
        print(split, len(part))


if __name__ == "__main__":
    main()

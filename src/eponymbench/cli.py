"""Three commands: generate the notes, run a system over them, score everything."""

import argparse

from . import ROOT, load_config
from .generate import build_notes, read_jsonl, write_jsonl

BENCHMARK = ROOT / "data" / "benchmark"
PREDICTIONS = ROOT / "predictions"
REPLICATES = PREDICTIONS / "replicates"  # extra training runs, test and free-form notes only
SPLITS = ("train", "validation", "test", "natural")


def generate(args):
    from .natural import parse_natural

    notes = build_notes(load_config())
    for split in SPLITS[:3]:
        write_jsonl(BENCHMARK / f"{split}.jsonl", [n for n in notes if n["split"] == split])
    natural = parse_natural()
    write_jsonl(BENCHMARK / "natural.jsonl", natural)
    print(f"Wrote {len(notes)} generated and {len(natural)} natural notes to {BENCHMARK}")


def load_notes():
    return [note for split in SPLITS for note in read_jsonl(BENCHMARK / f"{split}.jsonl")]


def predict_note(note, predict):
    spans = [[int(s.start), int(s.end), s.label, s.score] for s in predict(note["text"])]
    return dict(id=note["id"], spans=spans)


def run(args):
    from .systems import load

    notes = load_notes()[: args.limit]
    path = PREDICTIONS / f"{args.system}.jsonl"
    done = read_jsonl(path) if path.exists() and not args.fresh else []
    finished = {row["id"] for row in done}
    todo = [n for n in notes if n["id"] not in finished]
    predict = load(args.system) if todo else None
    for i, note in enumerate(todo, 1):
        done.append(predict_note(note, predict))
        if i % 200 == 0 or i == len(todo):  # a reclaimed session resumes from here
            write_jsonl(path, done)
            print(f"{args.system}: {i}/{len(todo)}", flush=True)
    print(f"{args.system}: predictions for {len(done)} notes in {path}")


def score(args):
    from .report import write_reports

    write_reports()


def main():
    parser = argparse.ArgumentParser(prog="eponymbench", description=__doc__)
    commands = parser.add_subparsers(required=True)
    commands.add_parser("generate", help="write the dataset").set_defaults(func=generate)
    p = commands.add_parser("run", help="run one system over every note")
    p.add_argument("--system", required=True, help="module name in eponymbench/systems")
    p.add_argument("--limit", type=int, help="only the first N notes")
    p.add_argument("--fresh", action="store_true", help="ignore saved predictions")
    p.set_defaults(func=run)
    commands.add_parser("score", help="write reports/").set_defaults(func=score)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

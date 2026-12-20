"""Print the version 2 test notes that were read against their labels: uv run python scripts/audit_sample_v2.py"""

import random

from eponymbench.v2.data import load_set

SAMPLE = (("medical", 26), ("person", 10), ("pair", 14), ("both", 10), ("identifier", 12))


def marked(note):
    text = note["text"]
    for s in sorted(note["spans"], key=lambda s: -s["start"]):
        tag = s["label"] + ("*" if s["target"] else "")
        text = f"{text[: s['start']]}<{tag}:{s['text']}>{text[s['end'] :]}"
    return text.replace("\n", " / ")


def main():
    rng, notes = random.Random(20261219), load_set("generated")
    for context, size in SAMPLE:
        group = [n for n in notes if n["context"] == context and n["role"] != "control"]
        for n in rng.sample(group, size):
            print(n["id"], context, "|", marked(n))


if __name__ == "__main__":
    main()

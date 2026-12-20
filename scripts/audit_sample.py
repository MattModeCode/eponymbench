"""Print a fixed random sample of notes with gold labels inline, for reading by eye.

<N:...> is a person's name, <C:...> a condition, and * marks the scored mention.
"""

import random

from eponymbench.cli import load_notes


def marked(note):
    text = note["text"]
    for s in sorted(note["spans"], key=lambda s: -s["start"]):
        tag = ("N" if s["label"] == "NAME" else "C") + ("*" if s["target"] else "")
        text = f"{text[: s['start']]}<{tag}:{s['text']}>{text[s['end'] :]}"
    return text.replace("\n", " / ")


if __name__ == "__main__":
    generated = [n for n in load_notes() if n["split"] != "natural"]
    for note in sorted(random.Random(100).sample(generated, 100), key=lambda n: n["id"]):
        print(note["id"], note["template"], note["role"], "|", marked(note))

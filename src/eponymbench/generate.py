"""Seeded generator for the collision benchmark. Same seed, same bytes."""

import csv
import json
import random
import re
from pathlib import Path

from . import templates as T

ROOT = Path(__file__).parents[2]
SOURCES = ROOT / "data" / "sources"
TOKEN = re.compile(r"\w+|[^\w\s]")

# Notes per eponym: each NAME and ambiguous-name note also gets a twin with a control surname.
PER_EPONYM = {"disease": 6, "name": 6, "ambiguous": 5, "collision": 3}
BANKS = {"disease": T.DISEASE, "name": T.NAME, "ambiguous": T.AMBIGUOUS, "collision": T.COLLISION}


def load_eponyms():
    return list(csv.DictReader(open(SOURCES / "eponyms.csv")))


def assign_splits(eponyms, counts, seed):
    """Split whole eponyms, taking the same number from each surname-frequency stratum."""
    splits = {}
    for stratum in ("common", "uncommon", "rare"):
        names = sorted(e["eponym"] for e in eponyms if e["stratum"] == stratum)
        random.Random(f"{seed}:split:{stratum}").shuffle(names)
        cut = counts["test"], counts["test"] + counts["validation"]
        for i, name in enumerate(names):
            splits[name] = "test" if i < cut[0] else "validation" if i < cut[1] else "train"
    return splits


def possessive(word):
    return word + ("'" if word.endswith("s") else "'s")


def make_slots(rng, row, surnames):
    """Draw every non-target value for one note, so that twins can share all of them."""
    female = row["sex"] == "F" or (row["sex"] != "M" and rng.random() < 0.5)
    last, doc = rng.sample(surnames, 2)
    dx, dx2 = rng.sample(T.DIAGNOSES, 2)
    age = rng.randint(24, 88)
    he, his, him = ("she", "her", "her") if female else ("he", "his", "him")
    first = rng.choice(T.FIRST_F if female else T.FIRST_M)
    return dict(
        people=dict(
            first=first,
            first_UP=first.upper(),
            last=last,
            doc=doc,
            dfirst=rng.choice(T.FIRST_F + T.FIRST_M),
            nfirst=rng.choice(T.FIRST_F + T.FIRST_M),
        ),
        text=dict(
            title="Ms." if female else "Mr.",
            man="woman" if female else "man",
            he=he,
            He=he.title(),
            his=his,
            His=his.title(),
            him=him,
            age=str(age),
            an="an" if 80 <= age <= 89 else "a",
            year=str(rng.randint(2005, 2022)),
            dx=dx,
            dx2=dx2,
            Dx=dx[0].upper() + dx[1:],
            sx=rng.choice(T.SYMPTOMS),
            time=f"{rng.randint(7, 19):02d}:{rng.choice(['00', '15', '30', '45'])}",
            bed=str(rng.randint(1, 32)),
            bp=f"{rng.randint(104, 158)}/{rng.randint(62, 94)}",
            hr=str(rng.randint(56, 98)),
            weeks=str(rng.randint(2, 12)),
            date=f"{rng.randint(2022, 2024)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            mrn=str(rng.randint(1_000_000, 9_999_999)),
        ),
        use_possessive=rng.random() < 0.5,
    )


def render(frame, slots, surname, eponym, head):
    """Fill a frame, recording each labelled span at the moment it is written."""
    text, spans = "", []
    condition = possessive(eponym) if slots["use_possessive"] else eponym
    suffix = condition[len(eponym) :]
    targets = {
        "E": (surname, "", "NAME"),
        "E_UP": (surname.upper(), "", "NAME"),
        "C": (eponym, "", "CLINICAL"),
        "C_UP": (eponym.upper(), "", "CLINICAL"),
        "C_poss": (eponym, possessive(eponym)[len(eponym) :], "CLINICAL"),
        "C_cond": (eponym, f"{suffix} {head}", "CLINICAL"),
        "C_cond_UP": (eponym.upper(), f"{suffix} {head}".upper(), "CLINICAL"),
    }
    for piece in re.split(r"(\{\w+\})", frame):
        key = piece[1:-1] if piece.startswith("{") else None
        if key is None:
            text += piece
        elif key in targets or key in slots["people"]:
            word, after, label = targets.get(key) or (slots["people"][key], "", "NAME")
            start, end = len(text), len(text) + len(word)
            spans.append(dict(start=start, end=end, text=word, label=label, target=key in targets))
            text += word + after
        else:
            text += slots["text"][key]
    return text, spans


def token_labels(text, spans):
    tokens, labels = [], []
    for m in TOKEN.finditer(text):
        hit = [s["label"] for s in spans if s["start"] <= m.start() and m.end() <= s["end"]]
        tokens.append(m.group())
        labels.append(hit[0] if hit else "OTHER")
    return tokens, labels


def pick_templates(rng, kind, n, split):
    """Test notes use held-out frames for half of each context (rounded up); the rest never do."""
    frames = sorted(BANKS[kind])
    seen = [f for f in frames if f not in T.HELD_OUT]
    if split != "test":
        return rng.sample(seen, n)
    held = [f for f in frames if f in T.HELD_OUT]
    n_held = (n + 1) // 2
    return rng.sample(held, n_held) + rng.sample(seen, n - n_held)


def build_notes(config):
    seed = config["seed"]
    eponyms = load_eponyms()
    splits = assign_splits(eponyms, config["eponyms_per_stratum"], seed)
    surnames = (SOURCES / "surnames.txt").read_text().split()
    notes = []
    for row in eponyms:
        name, split = row["eponym"], splits[row["eponym"]]
        for kind, n in PER_EPONYM.items():
            rng = random.Random(f"{seed}:{name}:{kind}")
            for template in pick_templates(rng, kind, n, split):
                slots = make_slots(rng, row, surnames)
                layout = [
                    rng.choice(T.HEADERS),
                    rng.choice(T.OPEN_UNNAMED),
                    rng.choice(T.OPEN_NAMED),
                    *rng.sample(T.FILLER, 2),
                    rng.choice(T.SIGN_OFF),
                ]
                notes += make_twins(row, split, kind, template, slots, layout, seed)
    for i, note in enumerate(notes):
        note["id"] = f"eb-{i:04d}"
    return notes


def make_twins(row, split, kind, template, slots, layout, seed):
    """One note, plus its minimal pairs: same text, with the role or the surname swapped."""
    name, control = row["eponym"], row["control"]
    frame = BANKS[kind][template]
    if kind == "ambiguous":
        lead, person, condition = frame
        versions = [
            ("name", name, f"{lead} {person}".replace("{X}", "{E}")),
            ("disease", name, f"{lead} {condition}".replace("{X}", "{C}")),
            ("control", control, f"{lead} {person}".replace("{X}", "{E}")),
        ]
    elif kind == "name":
        versions = [("name", name, frame), ("control", control, frame)]
    else:
        versions = [(kind if kind == "disease" else "both", name, frame)]

    header, unnamed, named, filler1, filler2, sign_off = layout
    anonymous = kind == "ambiguous" or template in T.TARGET_IS_PATIENT
    opening = unnamed if anonymous else named
    for role, surname, body in versions:
        lines = [header, f"{opening} {body}", f"{filler1} {filler2}", sign_off]
        text, spans = render("\n".join(lines), slots, surname, name, row["head"])
        tokens, labels = token_labels(text, spans)
        yield dict(
            split=split,
            context=kind,
            role=role,
            template=template,
            template_held_out=template in T.HELD_OUT,
            pair=f"{name}-{template}",
            eponym=name,
            stratum=row["stratum"],
            also=row["also"],
            seed=seed,
            text=text,
            spans=spans,
            tokens=tokens,
            labels=labels,
        )


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]

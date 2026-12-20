"""Seeded generator for version 2: six kinds of clash, varied styles, every identifier labelled."""

import csv
import random
import re

from .. import ROOT
from ..generate import read_jsonl
from . import patterns as P

DATA = ROOT / "data" / "v2"
SOURCES = DATA / "sources"
REMOVE = ["NAME", "DATE", "CONTACT", "ID", "LOCATION", "ORG", "AGE"]
KINDS = {  # groups of patterns -> the six kinds reported
    **{k: k for k in ("disease", "sign", "anatomy", "word")},
    **{"test": "test or procedure", "procedure": "test or procedure"},
    **{"device": "device or drug", "drug": "device or drug"},
}
NAME_SLOTS = ("first", "last", "doc", "doc2", "dfirst", "nfirst")
SLOT_LABELS = {
    **dict.fromkeys((*NAME_SLOTS, "sig"), "NAME"),
    **dict.fromkeys(("date", "shortdate", "monthday", "monthyear", "dob"), "DATE"),
    **dict.fromkeys(("phone", "fax", "email"), "CONTACT"),
    **dict.fromkeys(("mrn", "idnum"), "ID"),
    **dict.fromkeys(("street", "town", "town2", "zip"), "LOCATION"),
    **{"hosp": "ORG", "age90": "AGE"},
}
# notes per clash: the two roles appear about equally often, so the word itself gives nothing away
PER_CLASH = {
    "train": dict(medical=4, person=3, pairs=2, both=2),
    "validation": dict(medical=3, person=3, pairs=2, both=1),
    "test": dict(medical=4, person=4, pairs=3, both=2),
}
IDENTIFIER_NOTES = {"train": 700, "validation": 60, "test": 400}
MONTHS = "January February March April May June July August September October November December"
MONTHS = MONTHS.split()


def words(name):
    return (SOURCES / name).read_text().split("\n")[:-1]


def load_clashes():
    return list(csv.DictReader(open(SOURCES / "clashes.csv")))


def day(rng, year):
    y, m, d = year, rng.randint(1, 12), rng.randint(1, 28)
    month = MONTHS[m - 1]
    return rng.choice([
        f"{y}-{m:02d}-{d:02d}", f"{m:02d}/{d:02d}/{y}", f"{d}/{m}/{y}", f"{d:02d}.{m:02d}.{y}",
        f"{d} {month} {y}", f"{month} {d}, {y}", f"{d} {month[:3]} {y}", f"{d}/{m}/{y % 100:02d}",
    ])  # fmt: skip


def misspell(rng, name):
    """Double, drop or swap one letter, as hurried typing does."""
    if len(name) < 4:
        return name
    i = rng.randrange(1, len(name) - 1)
    return rng.choice([
        name[:i] + name[i] + name[i:], name[:i] + name[i + 1 :],
        name[:i] + name[i + 1] + name[i] + name[i + 2 :],
    ])  # fmt: skip


def fill(rng, part, people):
    """Every slot value for one note. Twins share all of them."""
    female = rng.random() < 0.5
    he, his, him = ("she", "her", "her") if female else ("he", "his", "him")
    first, dfirst, nfirst, hfirst = rng.sample(people["first"], 4)
    last, doc, doc2, hlast = rng.sample(people["last"], 4)
    town, town2, htown = rng.sample(P.TOWNS[part], 3)
    dx, dx2 = rng.sample(P.DIAGNOSES, 2)
    age, year = rng.randint(19, 89), rng.randint(2018, 2025)
    m, d = rng.choice(MONTHS), rng.randint(1, 28)
    ordinal = {1: "st", 2: "nd", 3: "rd", 21: "st", 22: "nd", 23: "rd"}.get(d, "th")
    us = lambda: f"{rng.randint(201, 989)}-555-01{rng.randint(0, 99):02d}"  # noqa: E731
    phones = [
        us(), us().replace("-", " "), us().replace("-", "."), f"({us()[:3]}) {us()[4:]}",
        f"07700 900{rng.randint(0, 999):03d}", f"+44 7700 900{rng.randint(0, 999):03d}",
        f"555-01{rng.randint(0, 99):02d}", f"{us()} ext {rng.randint(10, 999)}",
    ]  # fmt: skip
    # reserved example domains and fictional phone ranges only
    domain = rng.choice(["example.com", "example.org", "mail.example.net"])
    user = rng.choice([f"{nfirst}.{last}", f"{nfirst[0]}{last}", f"{last}{rng.randint(1, 99)}"])
    digits = lambda n: "".join(str(rng.randint(0, 9)) for _ in range(n))  # noqa: E731
    letters = "".join(rng.choices("ABCDEFGHJKLMNPRSTUVWXYZ", k=2))
    hospital = rng.choice(P.HOSPITALS[part]).format(town=htown, first=hfirst, last=hlast)
    a, b = rng.choices("ABCDEFGHJKLMNPRST", k=2)
    sig = rng.choice([a + b, f"{a}.{b}.", f"{a}.{b}.{doc2}", f"{a} {doc2}", f"{a}{doc2}", doc2])
    names = [first, last, doc, doc2, dfirst, nfirst]
    names = [misspell(rng, n) if rng.random() < 0.12 else n for n in names]
    return dict(
        zip(NAME_SLOTS, names, strict=True), sig=sig, date=day(rng, year),
        shortdate=rng.choice([f"{rng.randint(1, 12)}/{d}", f"{d} {m[:3]}", f"{m[:3]} {d}"]),
        monthday=rng.choice([f"{m} {d}", f"{d} {m}", f"{m} {d}{ordinal}"]),
        monthyear=rng.choice([f"{m} {year}", f"{rng.randint(1, 12):02d}/{year}"]),
        dob=day(rng, rng.randint(1935, 2006)),
        phone=rng.choice(phones), fax=rng.choice(phones), email=f"{user}@{domain}".lower(),
        mrn=rng.choice([digits(7), digits(8), f"{letters}{digits(6)}", f"{digits(3)}-{digits(4)}"]),
        idnum=rng.choice([f"{letters}-{digits(6)}", digits(10), f"{digits(4)} {digits(3)} {digits(3)}"]),
        street=f"{rng.randint(1, 980)} {rng.choice(P.STREETS)}", town=town, town2=town2,
        zip=rng.choice([digits(5), f"L{digits(1)}N {digits(1)}K{digits(1)}", f"SO{digits(2)} {digits(1)}BD"]),
        hosp=hospital, age90=str(rng.randint(90, 103)),
        title="Ms." if female else "Mr.", title2=rng.choice(["Mr.", "Mrs.", "Ms."]),
        man="woman" if female else "man", MF="F" if female else "M",
        he=he, He=he.title(), his=his, His=his.title(), him=him, age=str(age),
        year=str(rng.randint(2001, 2024)), n=str(rng.randint(2, 12)), bed=str(rng.randint(1, 40)),
        dx=dx, dx2=dx2, sx=rng.choice(P.SYMPTOMS), relative=rng.choice(P.RELATIVES),
        time=f"{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}", pain=str(rng.randint(0, 9)),
        bp=f"{rng.randint(95, 175)}/{rng.randint(55, 100)}", hr=str(rng.randint(52, 118)),
        sat=str(rng.randint(93, 100)),
    )  # fmt: skip


def render(frame, slots, surname, word, phrase):
    """Fill a frame, recording each labelled span as it is written."""
    text, spans = "", []

    def add(value, label=None, target=False):
        nonlocal text
        if label:
            spans.append(dict(start=len(text), end=len(text) + len(value), text=value,
                              label=label, target=target))  # fmt: skip
        text += value

    for piece in re.split(r"(\{\w+\})", frame):
        key = piece[1:-1] if re.fullmatch(r"\{\w+\}", piece) else None
        if key is None:
            add(piece)
        elif key == "E":
            add(surname, "NAME", True)
        elif key == "C":
            add(word, "CLINICAL", True)
        elif key == "P":
            opens = not text or text[-1] == "\n" or re.search(r"[.?!:] $", text)
            said = phrase[0].upper() + phrase[1:] if opens else phrase
            m = re.search(rf"\b{re.escape(word)}\b", said, re.I)
            add(said[: m.start()])
            add(m.group(), "CLINICAL", True)
            add(said[m.end() :])
        else:
            add(slots[key], SLOT_LABELS.get(key))
    return text, spans


def roughen(rng, text, spans):
    """Lower case, capitals and swapped letters, as in real notes. Lengths never change."""
    chars, roll = list(text), rng.random()
    if roll < 0.12:
        chars = list(text.lower())
    elif roll < 0.16:
        chars = list(text.upper())
    elif roll < 0.30:  # only the names lose their capitals, or gain them
        case = str.lower if rng.random() < 0.7 else str.upper
        for s in spans:
            if s["label"] == "NAME":
                chars[s["start"] : s["end"]] = case(s["text"])
    if rng.random() < 0.15:
        free = [
            m for m in re.finditer(r"[A-Za-z]{5,}", text)
            if not any(s["start"] < m.end() and m.start() < s["end"] for s in spans)
        ]  # fmt: skip
        for m in rng.sample(free, min(2, len(free))):
            i = rng.randrange(m.start() + 1, m.end() - 1)
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
    text = "".join(chars) if len(chars) == len(text) else text
    return text, [dict(s, text=text[s["start"] : s["end"]]) for s in spans]


def pick(rng, both, n, split):
    """(pattern, held out) choices. Test notes use held-out patterns at least half of the time."""
    seen, held = both
    if split != "test":
        return [(p, False) for p in rng.sample(seen, min(n, len(seen)))]
    n_held = n if not seen else (n + 1) // 2
    chosen = [(p, True) for p in rng.sample(held, min(n_held, len(held)))]
    return chosen + [(p, False) for p in rng.sample(seen, min(n - n_held, len(seen)))]


def compose(rng, body, split, part, people, patient):
    """Wrap the target sentences in a layout with filler and, sometimes, an identifier line."""
    layout = pick(rng, P.LAYOUT, 1, split if rng.random() < 0.5 else "train")[0][0]
    if patient:  # the target is the patient, so nobody else may be
        layout = re.sub(r"(Re|Patient): \{patient\}\|", "", layout)
    layout = layout.replace("{patient}", "{first} {last}").replace("|", "\n")
    extra = [p for p, _ in pick(rng, P.FILLER, rng.randint(0, 2), split)]
    if rng.random() < 0.3:
        extra.append(pick(rng, P.IDENTIFIER, 1, split)[0][0])
    rng.shuffle(extra)
    cut = rng.randint(0, len(extra))
    before, after = " ".join([*extra[:cut], ""]), " ".join(["", *extra[cut:]])
    frame = layout.replace("{body}", before + "{body}" + after)
    return (lambda b: frame.replace("{body}", b)), fill(rng, part, people)


def note(split, context, pattern, held, role, pair, row, **rest):
    return dict(
        source="generated", split=split, context=context, pattern=pattern, held_out=held, role=role,
        pair=pair, surname=row["surname"] if row else None,
        kind=KINDS[row["kind"]] if row else None, **rest,
    )  # fmt: skip


def clash_notes(row, split, part, people, seed):
    group, surname, control = row["kind"], row["surname"], row["control"]
    phrases = row["phrases"].split("; ")
    n = PER_CLASH[split]
    plans = [(c, p, h) for c, bank, k in (
        ("medical", getattr(P, group.upper()), n["medical"]),
        ("person", P.PERSON, n["person"]),
        ("both", P.BOTH, n["both"]),
    ) for p, h in pick(random.Random(f"{seed}:{surname}:{group}:{c}"), bank, k, split)]  # fmt: skip
    if group != "word":  # an everyday word on its own says nothing in these leads
        rng = random.Random(f"{seed}:{surname}:{group}:pair")
        bank = tuple(a + b for a, b in zip(P.PAIRS["any"], P.PAIRS[group], strict=True))
        plans += [("pair", p, h) for p, h in pick(rng, bank, n["pairs"], split)]

    for context, pattern, held in plans:
        key = f"{surname}:{group}:{pattern if context != 'pair' else pattern[0]}"
        rng = random.Random(f"{seed}:{key}")
        if context == "pair":
            lead, person, medical = pattern
            versions = [
                ("name", surname, f"{lead} {person}".replace("{X}", "{E}")),
                ("medical", surname, f"{lead} {medical}".replace("{X}", "{C}")),
                ("control", control, f"{lead} {person}".replace("{X}", "{E}")),
            ]
            patient, shown = True, lead
        else:
            patient, shown = pattern[0] == "@", pattern.lstrip("@")
            versions = [(context, surname, shown)]
            if context == "person":
                versions = [("name", surname, shown), ("control", control, shown)]
        frame, slots = compose(rng, shown, split, part, people, patient or context == "medical")
        phrase, rough = rng.choice(phrases), rng.random()
        for role, name, body in versions:
            text, spans = render(frame(body), slots, name, surname, phrase)
            text, spans = roughen(random.Random(f"{seed}:{key}:{rough}"), text, spans)
            yield note(split, context, shown, held, role, key, row, text=text, spans=spans)


def build_notes(seed):
    notes = []
    for split, part, pool in (
        ("train", 0, "train"),
        ("validation", 0, "train"),
        ("test", 1, "test"),
    ):
        firsts = words("first_names.txt")
        half = [f for i, f in enumerate(firsts) if (i % 4 == 0) == (pool == "test")]
        people = dict(first=half, last=words(f"surnames_{pool}.txt"))
        for row in load_clashes():
            if row["split"] == split:
                notes += clash_notes(row, split, part, people, seed)
        for i in range(IDENTIFIER_NOTES[split]):
            rng = random.Random(f"{seed}:identifier:{split}:{i}")
            chosen = pick(rng, P.IDENTIFIER, rng.randint(1, 3), split)
            body = " ".join(p for p, _ in chosen)
            frame, slots = compose(rng, body, split, part, people, False)
            text, spans = render(frame(body), slots, "", "", "")
            text, spans = roughen(rng, text, spans)
            held = any(h for _, h in chosen)
            notes.append(note(split, "identifier", body, held, None, f"identifier-{split}-{i}", None,
                              text=text, spans=spans))  # fmt: skip
    for i, n in enumerate(notes):
        n["id"] = f"v2-{i:05d}"
    return notes


def load(name):
    return read_jsonl(DATA / f"{name}.jsonl")

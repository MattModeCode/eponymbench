"""Build the notes that come from real text. Output goes to data/v2/local, which is not committed.

    python scripts/fetch_v2_articles.py
    uv run --with pyarrow python scripts/build_v2_real.py

case_*.jsonl    passages from open case reports (CC BY), with made-up people written into them
nemotron.jsonl  healthcare records from NVIDIA's Nemotron-PII (CC BY 4.0), training only
ecream.jsonl    712 real emergency notes from eCREAM (CC BY 4.0), testing only
"""

import ast
import csv
import json
import random
import re
import xml.etree.ElementTree as ET
from collections import Counter

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

from eponymbench import load_config
from eponymbench.generate import write_jsonl
from eponymbench.v2 import patterns as P
from eponymbench.v2.generate import (
    DATA,
    KINDS,
    SOURCES,
    fill,
    load_clashes,
    pick,
    render,
    roughen,
    words,
)

LOCAL = DATA / "local"
ECREAM = ("CLEF-eHealth/eCREAM-de_identification-EN", "351e581f792d873deeffdae2ef935d868e4b868b")
NEMOTRON = ("nvidia/Nemotron-PII", "b70ffaf5ff39e079776134c5bf4381f00a9fd1ed")
SEED = load_config()["seed"]
MONTH = "January|February|March|April|May|June|July|August|September|October|November|December"
# a sentence that may hold a real name, place, organization or date that nobody labelled
UNCLEAN = re.compile(
    rf"et al|\b(?:Dr|Prof|Mr|Mrs|Ms)\b|\b(?:by|and|of|from) [A-Z][a-z]+ (?:and|in \d)|\b(?:{MONTH})\b"
    r"|\b(?:19|20)\d\d\b|[Uu]niversity|[Hh]ospital|[Ii]nstitut|Cent(?:er|re)|\bInc\b|Ltd|GmbH|Corp"
    r"|\bUSA?\b|\bUK\b|https?:|\[\d|Fig|Table|®|™|consent|eponym"
    r"|\b(?:named|described|discovered|coined|introduced|proposed|reported) (?:after|by|in)\b"
    r"|\((?:[A-Z]\w+,? ?)+, [A-Z]"  # (Maker, City
)
KEEP = "CLINICAL"


def download(dataset, split):
    name, revision = dataset
    file = f"data/{split}-00000-of-00001.parquet"
    return hf_hub_download(name, file, repo_type="dataset", revision=revision)


def paragraphs(path):
    body = ET.parse(path).getroot().find("body")
    if body is None:
        return
    for parent in body.iter():
        for child in list(parent):
            if child.tag in ("xref", "fig", "table-wrap", "disp-formula", "sup"):
                # drop the reference but keep the text that follows it
                i = list(parent).index(child)
                tail = child.tail or ""
                if i:
                    parent[i - 1].tail = (parent[i - 1].tail or "") + tail
                else:
                    parent.text = (parent.text or "") + tail
                parent.remove(child)
    for p in body.iter("p"):
        text = re.sub(r"\s+", " ", "".join(p.itertext())).strip()
        text = re.sub(r"\s*[\[(][\s,;–-]*[\])]", "", text)
        yield re.sub(
            r"([.,;])(?:\s*[,–-](?=\s|$))+", r"\1", text
        )  # commas between dropped citations


def passages(path, pattern, longest=130):
    """Runs of clean sentences around each use of the term."""
    for text in paragraphs(path):
        sentences = re.split(r"(?<=[.?!])\s+(?=[A-Z])", text)
        clean = [not UNCLEAN.search(s) for s in sentences]
        for i, s in enumerate(sentences):
            if not (clean[i] and pattern.search(s)):
                continue
            a = b = i
            size = len(s.split())
            while True:  # grow both ways while the passage stays clean and short
                options = [
                    j for j in (a - 1, b + 1)
                    if 0 <= j < len(sentences) and clean[j]
                    and size + len(sentences[j].split()) <= longest
                ]  # fmt: skip
                if not options:
                    break
                j = options[0]
                size += len(sentences[j].split())
                a, b = min(a, j), max(b, j)
            if 25 <= size <= longest:
                yield " ".join(sentences[a : b + 1])
                break


def case_notes(split):
    part, pool = (1, "test") if split == "test" else (0, "train")
    clashes = [c for c in load_clashes() if c["kind"] != "word"]
    phrases = {(c["surname"], c["kind"]): c["phrases"].split("; ") for c in clashes}
    control = {c["surname"]: c["control"] for c in clashes}
    blocked = {c["surname"] for c in clashes if c["split"] == "test"} if split != "test" else set()
    every = re.compile(rf"\b(?:{'|'.join(sorted(control))})\b")
    firsts = [f for i, f in enumerate(words("first_names.txt")) if (i % 4 == 0) == (pool == "test")]
    people = dict(first=firsts, last=words(f"surnames_{pool}.txt"))
    status = json.loads((LOCAL / "pmc" / "status.json").read_text())
    given = {f for f in words("first_names.txt")}
    own = sorted({c["surname"] for c in clashes if c["split"] == split})
    for row in csv.DictReader(open(SOURCES / "articles.csv")):
        if row["split"] != split or status[row["pmcid"]] != "ok":
            continue
        surname, kind = row["surname"], row["kind"]
        term = re.compile("|".join(re.escape(p) for p in phrases[surname, kind]), re.I)
        found = list(passages(LOCAL / "pmc" / f"{row['pmcid']}.xml", term))
        for i, text in enumerate(found[: 1 if split == "test" else 2]):
            if any(m.group() in blocked for m in every.finditer(text)):
                continue
            # "Alfred Fournier" is the real person, not the disease
            if any(a in given for a in re.findall(rf"([A-Z]\w+) (?:{every.pattern})", text)):
                continue
            rng = random.Random(f"{SEED}:case:{row['pmcid']}:{i}")
            role = rng.choice(
                ["name", "control"] if split == "test" else ["name", "other", "control"]
            )
            who = {"name": surname, "other": rng.choice(own), "control": control[surname]}[role]
            slots = fill(rng, part, people)
            female = len(re.findall(r"\b(?:she|her|woman|female)\b", text, re.I))
            male = len(re.findall(r"\b(?:he|his|him|man|male)\b", text, re.I))
            if female != male:
                f = female > male
                slots |= dict(title="Ms." if f else "Mr.", he="she" if f else "he",
                              He="She" if f else "He", his="her" if f else "his", man="woman" if f else "man",
                              His="Her" if f else "His", him="her" if f else "him")  # fmt: skip
            # `\x01` marks the term, so that the generator's renderer can write and label it
            body = re.sub(r"[{}]", "", text)
            spots = [m.start() for m in re.finditer(r"\b[Tt]he patient\b(?!['’]s)", body)]
            for at in reversed(sorted(rng.sample(spots, min(2, len(spots))))):
                body = body[:at] + "{title} {E}" + body[at + len("the patient") :]
            sentence, _ = pick(rng, P.PERSON, 1, split)[0]
            extra = [pick(rng, P.IDENTIFIER, 1, split)[0][0]] if rng.random() < 0.5 else []
            patient = sentence[0] == "@"
            if patient or not spots:
                lines = [sentence.lstrip("@"), body, *extra]
            else:  # the patient is already named, so this sentence is about someone else
                lines = [body, sentence.replace("{E}", "{doc}"), *extra]
            written, spans = render(" ".join(lines), slots, who, "", "")
            for m in every.finditer(written):
                if not any(s["start"] < m.end() and m.start() < s["end"] for s in spans):
                    near = written[max(0, m.start() - 40) : m.end() + 40]
                    spans.append(dict(start=m.start(), end=m.end(), text=m.group(), label=KEEP,
                                      target=m.group() == surname and bool(term.search(near))))  # fmt: skip
            spans.sort(key=lambda s: s["start"])
            written, spans = roughen(rng, written, spans)
            yield dict(
                id=f"case-{row['pmcid']}-{i}", source="case", split=split, context="case report",
                pattern=sentence.lstrip("@"), held_out=split == "test", role=role,
                pair=row["pmcid"], surname=surname, kind=KINDS[kind], text=written, spans=spans,
            )  # fmt: skip


NEMOTRON_LABELS = {
    **dict.fromkeys(("first_name", "last_name"), "NAME"),
    **dict.fromkeys(("date", "date_of_birth", "date_time"), "DATE"),
    **dict.fromkeys(("email", "phone_number", "fax_number", "url"), "CONTACT"),
    **dict.fromkeys(("street_address", "city", "county", "postcode", "coordinate"), "LOCATION"),
    **dict.fromkeys(
        ("medical_record_number", "health_plan_beneficiary_number", "biometric_identifier", "pin",
         "password", "unique_id", "certificate_license_number", "credit_debit_card", "ssn",
         "user_name", "national_id", "http_cookie", "swift_bic", "customer_id", "mac_address",
         "account_number", "bank_routing_number", "employee_id", "device_identifier", "ipv4",
         "ipv6", "license_plate", "cvv", "api_key"), "ID"),
    # no loss on these: whether to remove them depends on the rule book
    **dict.fromkeys(("state", "country", "company_name"), "IGNORE"),
}  # fmt: skip


def nemotron_notes(limit=2000):
    path = download(NEMOTRON, "train")
    table = pq.read_table(path, columns=["uid", "domain", "text", "spans"],
                          filters=[("domain", "=", "Healthcare")]).to_pylist()  # fmt: skip
    held_out = [c for c in load_clashes() if c["split"] == "test" and c["kind"] != "word"]
    surnames = "|".join(c["surname"] for c in held_out)
    blocked = re.compile(rf"\b(?:{surnames})\b", re.I)
    why, kept = Counter(), []
    for r in table:
        text = r["text"]
        raw = ast.literal_eval(r["spans"]) if isinstance(r["spans"], str) else r["spans"]
        covered = {i for s in raw for i in range(s["start"], s["end"])}
        names = {s["text"] for s in raw if s["label"] in ("first_name", "last_name")}
        titled = re.finditer(r"\b(?:Dr|Mr|Mrs|Ms|Prof)\.? ([A-Z]\w+)", text)
        if any(text[s["start"] : s["end"]] != s["text"] for s in raw):
            why["misplaced label"] += 1
        elif any(m.start(1) not in covered for m in titled) or any(
            m.start() not in covered
            for n in names if len(n) > 2 for m in re.finditer(rf"\b{re.escape(n)}\b", text)
        ):  # fmt: skip
            why["missed name"] += 1
        elif blocked.search(text):
            why["holds a test surname"] += 1
        elif len(text.split()) > 200:
            why["too long"] += 1
        else:
            spans = []
            for s in sorted(raw, key=lambda s: s["start"]):
                label = NEMOTRON_LABELS.get(s["label"])
                if s["label"] == "age" and s["text"].isdigit() and int(s["text"]) > 89:
                    label = "AGE"
                if label:
                    spans.append(dict(start=s["start"], end=s["end"], text=s["text"], label=label,
                                      target=False))  # fmt: skip
            kept.append(dict(id=f"nemotron-{r['uid']}", source="nemotron", split="train", text=text,
                             spans=spans))  # fmt: skip
    print("Nemotron:", len(table), "records, usable", len(kept), dict(why))
    return random.Random(SEED).sample(kept, min(limit, len(kept)))


ECREAM_LABELS = dict(
    NAME="NAME", DATE="DATE", PHONE_NUMBER="CONTACT", EMAIL_ADDRESS="CONTACT",
    HEALTHCARE_ORGANISATION="ORG", LOCATION="LOCATION",
)  # fmt: skip
WEEKDAY_OR_YEAR = re.compile(r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|\d{4}", re.I)


def ecream_notes():
    """Family words ("son-in-law"), bare years and weekdays are not identifiers under HIPAA."""
    terms = re.compile((SOURCES / "ecream_terms.txt").read_text().strip(), re.I)
    for split in ("train", "dev"):
        path = download(ECREAM, split)
        for r in pq.read_table(path).to_pylist():
            spans = []
            for s in r["spans"]:
                label = ECREAM_LABELS.get(s["pii_type_category"])
                if label == "DATE" and WEEKDAY_OR_YEAR.fullmatch(s["text"].strip()):
                    label = "IGNORE"
                if label:
                    spans.append(dict(start=s["begin"], end=s["end"], text=s["text"], label=label,
                                      target=label != "IGNORE"))  # fmt: skip
            for m in terms.finditer(r["text"]):
                start, end = m.span("term")
                if not any(s["start"] < end and start < s["end"] for s in spans):
                    spans.append(
                        dict(start=start, end=end, text=m["term"], label=KEEP, target=True)
                    )
            yield dict(id=f"ecream-{split}-{r['id']}", source="ecream", split="test",
                       context="emergency note", pattern=None, held_out=True, role=None, pair=None,
                       surname=None, kind=None, text=r["text"],
                       spans=sorted(spans, key=lambda s: s["start"]))  # fmt: skip


def main():
    for split in ("train", "validation", "test"):
        notes = list(case_notes(split))
        write_jsonl(LOCAL / f"case_{split}.jsonl", notes)
        print(split, "case passages", len(notes))
    write_jsonl(LOCAL / "nemotron.jsonl", nemotron_notes())
    if (SOURCES / "ecream_terms.txt").exists():
        write_jsonl(LOCAL / "ecream.jsonl", list(ecream_notes()))


if __name__ == "__main__":
    main()

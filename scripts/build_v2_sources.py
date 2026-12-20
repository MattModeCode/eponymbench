"""Check the hand-written clash candidates and collect open case reports that use them.

Writes data/v2/sources/clashes.csv and articles.csv, which are committed, and caches downloads in
data/v2/local, which is not. Needs the Census surname file:

    python scripts/build_v2_sources.py names.zip
"""

import csv
import io
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
SOURCES = ROOT / "data" / "v2" / "sources"
CACHE = ROOT / "data" / "v2" / "local" / "pmc"
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
OPEN_CASE_REPORT = 'PUB_TYPE:"case-report" AND OPEN_ACCESS:y AND LICENSE:"cc by" AND LANG:eng'
SEED = 20261219
MIN_ARTICLES = 3  # a phrase that fewer open case reports use is dropped as too rare or misnamed
PER_TERM = 6


def census_counts(path):
    archive = zipfile.ZipFile(path)
    name = next(n for n in archive.namelist() if n.endswith(".csv"))
    rows = csv.DictReader(io.TextIOWrapper(archive.open(name), "utf-8"))
    return {r["name"]: int(r["count"]) for r in rows if r["name"] != "ALL OTHER NAMES"}


def fetch(url, cached):
    if cached.exists():
        return cached.read_text("utf-8")
    for attempt in range(4):
        try:
            text = urllib.request.urlopen(url, timeout=60).read().decode("utf-8")
            cached.write_text(text, "utf-8")
            return text
        except OSError:
            time.sleep(2**attempt)
    return None


def search(phrase):
    query = f'"{phrase}" AND {OPEN_CASE_REPORT}' if phrase else OPEN_CASE_REPORT
    params = dict(query=query, format="json", pageSize=100, resultType="lite")
    key = re.sub(r"\W+", "_", phrase or "general")
    text = fetch(f"{API}search?{urllib.parse.urlencode(params)}", CACHE / f"search_{key}.json")
    if text is None:
        return 0, []
    found = json.loads(text)
    return found["hitCount"], [r["pmcid"] for r in found["resultList"]["result"] if "pmcid" in r]


def candidates():
    kind = None
    for line in (SOURCES / "clash_candidates.txt").read_text().splitlines():
        if line.startswith("["):
            kind = line.strip("[]")
        elif line and not line.startswith("#"):
            surname, phrases = line.split(": ", 1)
            yield surname, kind, phrases.split("; ")


def version_1():
    """Version 1 eponyms keep their split, so its test set stays unseen."""
    sys.path.insert(0, str(ROOT / "src"))
    from eponymbench import load_config
    from eponymbench.generate import assign_splits, load_eponyms

    rows, config = load_eponyms(), load_config()
    splits = assign_splits(rows, config["eponyms_per_stratum"], config["seed"])
    return {r["eponym"]: (splits[r["eponym"]], r["head"]) for r in rows}


def assign(rows, fixed):
    """Split by surname. Anatomy is never trained on, to test a kind of clash the model never saw."""
    splits = dict(fixed)
    for r in rows:
        if r["kind"] == "anatomy":
            splits.setdefault(r["surname"], "test")
    for kind in sorted({r["kind"] for r in rows}):
        new = sorted({r["surname"] for r in rows if r["kind"] == kind} - splits.keys())
        random.Random(f"{SEED}:{kind}").shuffle(new)
        for i, surname in enumerate(new):
            share = i / len(new)
            splits[surname] = "test" if share < 0.28 else "validation" if share < 0.38 else "train"
    for r in rows:
        r["split"] = splits[r["surname"]]
    return [r for r in rows if r["kind"] != "anatomy" or r["split"] == "test"]


def main(census_path):
    CACHE.mkdir(parents=True, exist_ok=True)
    census = census_counts(census_path)
    old = version_1()
    listed = [(e, "disease", [f"{e} {head}"]) for e, (_, head) in old.items()]
    listed += [c for c in candidates() if not (c[1] == "disease" and c[0] in old)]

    words = {p for _, kind, phrases in listed if kind != "word" for p in phrases}
    with ThreadPoolExecutor(8) as pool:
        hits = dict(zip(sorted(words), pool.map(search, sorted(words)), strict=True))

    rows, dropped = [], []
    for surname, kind, phrases in listed:
        count = census.get(re.sub(r"\W", "", surname).upper(), 0)
        whole = [p for p in phrases if re.search(rf"\b{re.escape(surname)}\b", p, re.I)]
        kept = [p for p in whole if kind == "word" or hits[p][0] >= MIN_ARTICLES or surname in old]
        if count < 100 and surname not in old:
            dropped.append(f"{surname} ({kind}): not a listed surname")
        elif not kept:
            dropped.append(f"{surname} ({kind}): {phrases} too rare")
        else:
            articles = sum(hits[p][0] for p in kept) if kind != "word" else ""
            rows.append(dict(surname=surname, kind=kind, phrases="; ".join(kept),
                             census_count=count, articles=articles))  # fmt: skip
    rows = assign(rows, {e: split for e, (split, _) in old.items()})

    # a matched ordinary surname for each clash surname, closest in frequency and used only once
    taken_words = {c[0].upper() for c in listed}
    taken_words |= {w.strip().upper() for w in open("/usr/share/dict/words")}
    taken_words |= {*(ROOT / "data/sources/mesh_eponym_lexicon.txt").read_text().upper().split()}
    free = sorted((n, c) for n, c in census.items() if n not in taken_words)
    controls = {}
    for r in sorted(rows, key=lambda r: -r["census_count"]):
        if r["surname"] not in controls:
            best = min(free, key=lambda f: abs(f[1] - r["census_count"]))
            free.remove(best)
            controls[r["surname"]] = best[0].title()
        r["control"] = controls[r["surname"]]
    fields = ["surname", "kind", "split", "phrases", "census_count", "articles", "control"]
    with open(SOURCES / "clashes.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["kind"], r["surname"])))

    # other surnames for everyone else in the notes: disjoint pools for training and testing
    rng = random.Random(f"{SEED}:surnames")
    ordinary = [n.title() for n, c in free if c >= 500]
    rng.shuffle(ordinary)
    for name, part in (("train", ordinary[:3000]), ("test", ordinary[3000:4000])):
        (SOURCES / f"surnames_{name}.txt").write_text("\n".join(sorted(part)) + "\n")

    # articles: one split each, so no case report appears on both sides
    taken = {}
    order = {"test": 0, "validation": 1, "train": 2}
    for r in sorted(rows, key=lambda r: (order[r["split"]], r["surname"], r["kind"])):
        if r["kind"] == "word":
            continue
        ids = [i for p in r["phrases"].split("; ") for i in hits[p][1]]
        picked = [i for i in dict.fromkeys(ids) if i not in taken][:PER_TERM]
        taken |= {i: (r["split"], r["surname"], r["kind"]) for i in picked}
    with open(SOURCES / "articles.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["pmcid", "split", "surname", "kind"])
        writer.writerows([i, *v] for i, v in sorted(taken.items()))
    print(f"kept {len(rows)} clashes, dropped {len(dropped)}; {len(taken)} articles")
    print("\n".join(dropped))


if __name__ == "__main__":
    main(sys.argv[1])

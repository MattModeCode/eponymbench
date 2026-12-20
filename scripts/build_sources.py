"""Rebuild the committed source tables from MeSH and the 2010 US Census surname list.

Only needed to change the source data; the benchmark itself reads the committed CSVs.
Both inputs are US government works in the public domain.

    python scripts/build_sources.py d2025.bin names.zip /usr/share/dict/words
"""

import csv
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).parent.parent / "data" / "sources"


def mesh_disease_terms(path):
    """Map every MeSH disease term (heading or entry term) to (ID, heading)."""
    terms = {}
    for record in Path(path).read_text("utf-8", errors="replace").split("*NEWRECORD"):
        ui = re.search(r"^UI = (\S+)", record, re.M)
        heading = re.search(r"^MH = (.+)", record, re.M)
        trees = re.findall(r"^MN = (\S+)", record, re.M)
        if not ui or not any(t.startswith(("C", "F03")) for t in trees):
            continue
        entries = re.findall(r"^(?:PRINT )?ENTRY = ([^|\n]+)", record, re.M)
        for term in [heading[1], *entries]:
            term = term.strip()
            if term.count(", ") == 1:  # MeSH files "Crohn Disease" as "Disease, Crohn" too
                term = " ".join(reversed(term.split(", ")))
            terms.setdefault(term, (ui[1], heading[1].strip()))
    return terms


def census_counts(path):
    archive = zipfile.ZipFile(path)
    name = next(n for n in archive.namelist() if n.endswith(".csv"))
    rows = csv.DictReader(io.TextIOWrapper(archive.open(name), "latin-1"))
    return {r["name"]: int(r["count"]) for r in rows if r["name"] != "ALL OTHER NAMES"}


def main(mesh_path, census_path, words_path):
    terms, census = mesh_disease_terms(mesh_path), census_counts(census_path)
    words = {w.strip().upper() for w in open(words_path) if w.strip().islower()}

    # A possessive MeSH term ("Crohn's Disease") marks an eponym without any hand curation.
    lexicon = {m[1] for t in terms if (m := re.match(r"([A-Z][a-z]+)(?:'s|') [A-Z][a-z]+", t))}
    (OUT / "mesh_eponym_lexicon.txt").write_text("\n".join(sorted(lexicon)) + "\n")

    conditions = list(csv.DictReader(open(OUT / "conditions.csv")))
    eponyms = {c["eponym"].upper() for c in conditions}
    reserved = eponyms | {e.upper() for e in lexicon} | words
    pool = sorted((n for n in census if n not in reserved and len(n) > 3), key=census.get)

    rows, used = [], set()
    for c in conditions:
        name, count = c["eponym"], census.get(c["eponym"].upper(), 0)
        assert count >= 100, f"{name}: not a surname in the Census list"
        pattern = re.compile(rf"\b{name}('s|s'|s|')? ", re.I)
        head = c["head"].split()[-1]
        match = [t for t in terms if pattern.search(t) and head in t.lower()]
        assert match, f"{name} {c['head']}: no MeSH disease term"
        mesh_id, heading = terms[min(match, key=lambda t: (len(t), t))]
        # Hash order, not alphabetical: ties at low counts would otherwise all start with "Ab".
        band = max(3, count * 0.02)
        near = [n for n in pool if n not in used and abs(census[n] - count) <= band]
        if not near:
            near = [min((n for n in pool if n not in used), key=lambda n: abs(census[n] - count))]
        control = min(near, key=lambda n: hashlib.sha256(n.encode()).hexdigest())
        used.add(control)
        stratum = "common" if count >= 20_000 else "uncommon" if count >= 1_000 else "rare"
        rows.append(c | dict(mesh_id=mesh_id, mesh_heading=heading, census_count=count,
                             stratum=stratum, control=control.title(),
                             control_count=census[control]))  # fmt: skip
    with open(OUT / "eponyms.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    # Everyday surnames for incidental people, minus anything that is also an eponym or a word.
    everyday = sorted((n for n in pool if n not in used), key=lambda n: -census[n])[:200]
    (OUT / "surnames.txt").write_text("\n".join(sorted(n.title() for n in everyday)) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])

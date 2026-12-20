"""Download the case reports listed in articles.csv from PubMed Central's public bucket.

Keeps an article only if its own record says CC BY and not retracted. Safe to rerun.
"""

import csv
import json
import re
from concurrent.futures import ThreadPoolExecutor

from build_v2_sources import CACHE, SOURCES, fetch

BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com/"


def article(pmcid):
    listing = fetch(f"{BUCKET}?list-type=2&prefix={pmcid}.", CACHE / f"{pmcid}.list")
    versions = [int(v) for v in re.findall(rf"<Key>{pmcid}\.(\d+)/", listing or "")]
    if not versions:
        return "not in the bucket"
    folder = f"{pmcid}.{max(versions)}"
    record = fetch(f"{BUCKET}{folder}/{folder}.json", CACHE / f"{pmcid}.json")
    if record is None:
        return "no record"
    record = json.loads(record)
    if record["license_code"] != "CC BY" or record["is_retracted"]:
        return f"{record['license_code']}, retracted: {record['is_retracted']}"
    found = fetch(f"{BUCKET}{folder}/{folder}.xml", CACHE / f"{pmcid}.xml")
    return "ok" if found else "no text"


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    ids = [r["pmcid"] for r in csv.DictReader(open(SOURCES / "articles.csv"))]
    with ThreadPoolExecutor(12) as pool:
        results = dict(zip(ids, pool.map(article, ids), strict=True))
    (CACHE / "status.json").write_text(json.dumps(results, indent=0))
    for status in sorted(set(results.values())):
        print(list(results.values()).count(status), status)


if __name__ == "__main__":
    main()

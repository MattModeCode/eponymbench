# EponymBench version 2

Version 1 asked whether a tool can tell Mr. Graves from Graves disease. Version 2 widens that to six
kinds of clash, every identifier in a note, published case reports and real emergency notes. Version 1
is unchanged and still has its own [datasheet](https://github.com/MattModeCode/eponymbench/blob/main/data/benchmark/README.md).

The pass marks and scoring rules were fixed in [PROTOCOL.md](PROTOCOL.md) before any model was trained. The
[write-up](https://github.com/MattModeCode/eponymbench/blob/main/docs/writeup_v2.md) says which ones were met.

## Contents

| Set | Notes | Text published here? | Use |
|---|---:|---|---|
| `train.jsonl` | 4318 | yes | training |
| `validation.jsonl` | 626 | yes | checking a run, choosing a cut-off |
| `test.jsonl` | 3607 | yes | testing |
| Case-report passages | 1125 train, 239 validation, 564 test | article IDs, script and masked answer keys | training and testing |
| Nemotron-PII healthcare records | 2000 | script only | training |
| eCREAM emergency notes | 712 | masked answer key and script | testing only |

In a masked answer key every letter and digit is an `x`. That is enough to score saved predictions.

## Clashes

406 pairs of a surname and a medical term, over 386 surnames.

| Kind | Clashes | Example |
|---|---:|---|
| Disease | 110 | Mr. Graves, Graves disease |
| Sign | 48 | Dr. Murphy, Murphy sign |
| Test or procedure | 85 | Ms. Whipple, Whipple procedure |
| Device or drug | 38 | Mr. Foley, Foley catheter |
| Anatomy | 40 | Ms. Willis, circle of Willis |
| Everyday word | 85 | Mr. Brown, brown sputum |

- A surname is kept if at least 100 people had it in the 2010 US Census.
- A medical term is kept if at least three open case reports use it. Version 1's 60 were already
  checked against MeSH. Everyday words have no such check.
- 128 of 534 candidates were dropped. The new candidates are in
  [sources/clash_candidates.txt](sources/clash_candidates.txt), and version 1's are in its own list.
- **Anatomy appears only in the test.** It shows how a model handles a kind of clash it never saw.

## How the test is kept apart

- A test surname is never labelled in training, in any source.
- 90 of 292 clash, person and identifier patterns appear only in test notes.
- First names, other surnames, towns and hospital names come from separate lists.
- No case report is in two splits.
- Tests in `tests/test_v2.py` check the first two, and file hashes in `lock.json` show that the test has
  not changed since it was locked.

## Labels

`NAME`, `DATE`, `CONTACT`, `ID`, `LOCATION`, `ORG` and `AGE` (90 and over) should be removed.
`CLINICAL` is a medical term that should stay. `IGNORE` is neither trained on nor scored. `target` marks
the mention a note was written to test.

Bare years, weekdays, states, countries and family words are not identifiers here, following HIPAA's Safe
Harbor list.

Labels come from the generator. 82 test notes were read against theirs and none was wrong. See
[the audit](https://github.com/MattModeCode/eponymbench/blob/main/docs/label_audit_v2.md).

## Sources

| Source | Licence | What was done |
|---|---|---|
| [eCREAM](https://huggingface.co/datasets/CLEF-eHealth/eCREAM-de_identification-EN) | CC BY 4.0 | All 712 English notes, used for testing only. The authors translated them from Italian and replaced the names. 99 medical terms named after people were added to the labels |
| [PubMed Central](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) case reports | CC BY, checked per article | Passages of 25 to 130 words, with made-up people and identifiers added. [sources/articles.csv](sources/articles.csv) lists the 1,851 articles. Two are skipped: one is retracted and one has no licence |
| [Nemotron-PII](https://huggingface.co/datasets/nvidia/Nemotron-PII) | CC BY 4.0 | Synthetic healthcare records. 590 of 3,630 were dropped, 360 of them for misplaced labels. 2,000 of the rest are used |
| US Census 2010 surnames | Public domain | Surname counts |

## Limits

- **The real notes hold only 74 names.** One missed name moves the rate by 1.4 points.
- **The test is not blind.** Samples and label lists of the real notes were read while the sentence
  patterns were written, so their typing style was imitated.
- **Generated training and test notes have the same author,** which flatters a model trained here.
- **Case reports are edited prose,** not clinic notes, and the sentence naming a person was added to them.
  A few real place names in them are not labelled.
- **English only, and no clinician reviewed it.** A good score does not make a tool safe for real records.

## Rebuild

```bash
uv run python -m eponymbench.v2.data                                # generated notes, same bytes
uv run python scripts/fetch_v2_articles.py                          # case reports
uv run --with pyarrow python scripts/build_v2_real.py               # real-text notes
uv run python -m eponymbench.v2.data --gold                         # masked answer keys
```

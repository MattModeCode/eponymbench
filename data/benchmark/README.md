---
license: [mit, cc-by-4.0]
language: [en]
task_categories: [token-classification]
tags: [medical, clinical, de-identification, privacy, synthetic]
size_categories: [10K<n<100K]
pretty_name: EponymBench
configs:
  - config_name: generated
    default: true
    data_files:
      - {split: train, path: train.jsonl}
      - {split: validation, path: validation.jsonl}
      - {split: test, path: test.jsonl}
  - config_name: natural
    data_files:
      - {split: test, path: natural.jsonl}
  - config_name: v2
    data_files:
      - {split: train, path: v2/train.jsonl}
      - {split: validation, path: v2/validation.jsonl}
      - {split: test, path: v2/test.jsonl}
---

# EponymBench

Graves is a disease and a surname. A de-identification tool has to delete Mr. Graves and keep Graves
disease. This dataset tests both halves of that job on the same 60 words.

Every version 1 note is invented, and so is every note you can load from this page. Version 2 was also tested on 712
real emergency notes. Only a masked answer key for those is here, with every letter and digit replaced by `x`.

Code, scorer and results: https://github.com/MattModeCode/eponymbench

```python
from datasets import load_dataset

notes = load_dataset("MattModeCode/eponymbench", "generated", split="test")
free_form = load_dataset("MattModeCode/eponymbench", "natural", split="test")
version_2 = load_dataset("MattModeCode/eponymbench", "v2", split="test")
```

The `v2` configuration is a separate, larger set: 406 clashes of six kinds, with every identifier labelled. It has
its own [datasheet](https://github.com/MattModeCode/eponymbench/blob/main/data/v2/README.md), which lists its outside
sources and their CC BY licences. The rest of this page
is about version 1.

## Purpose

De-identification benchmarks count missed names. They seldom count the diagnoses a tool destroys, and
they seldom put the two on the same word. EponymBench does both, so a tool cannot look good by deleting
everything or by trusting every disease name.

## Contents

| Split | Notes | Eponyms | Use |
|---|---:|---:|---|
| train | 1188 | 33 | fine-tuning |
| validation | 324 | 9 | choosing a threshold |
| test | 648 | 18 | reporting |
| natural (test) | 50 | 18, the same as test | reporting, outside the generator's sentence frames |

Each eponym gets 36 generated notes:

| Context | Notes | What it looks like |
|---|---:|---|
| `disease` | 6 | "Assessment: Bell's palsy, stable on current treatment." |
| `name` | 6, plus 6 controls | "Referred by Dr. Bell for numbness in both hands." |
| `ambiguous` | 10, plus 5 controls | "Discussed at handover: Bell." Only the next sentence says which. |
| `collision` | 3 | The patient and the condition share the word in one note. |

- **Minimal pairs.** The two halves of an ambiguous pair share `pair` and are identical up to the
  second sentence of the key passage.
- **Controls** are the same note with an ordinary surname of nearly the same frequency. They separate
  "this tool misses names in this kind of sentence" from "this tool misses names that are diseases".
- **Held out twice.** No eponym appears in two splits, and 14 of the 46 sentence frames appear only in
  `test`.

### Fields

| Field | Meaning |
|---|---|
| `text` | the note |
| `spans` | character offsets, `label` (`NAME` or `CLINICAL`), and `target`, true for the scored word |
| `tokens`, `labels` | the same annotation per token, with `OTHER` elsewhere |
| `context`, `role`, `pair`, `template`, `template_held_out` | where the note sits in the design |
| `eponym`, `stratum`, `also` | the word, how common the surname is, and whether it is also a given name or an ordinary word |
| `split`, `seed`, `id` | bookkeeping |

In `natural`, design fields that do not apply are null.

## Construction

1. **Eponyms.** 60 conditions, kept only if the condition is a disease term in MeSH 2025 and the surname
   has at least 100 bearers in the 2010 US Census. 20 are common surnames (20,000 bearers or more), 20
   uncommon and 20 rare.
2. **Controls.** For each eponym, a surname with a close Census count that is not a medical eponym. 58 of the 60 are
   within 2%. Wilson's control is 2.2% off and Williams's is 12.3% off, as few surnames are that common.
3. **Notes.** A seeded generator fills 46 sentence frames and adds routine clinical filler. The same seed
   gives the same bytes.
4. **Labels** come from the generator, not from annotators. A sample of 100 notes was read against its
   labels and no errors were found.
5. **Free-form notes.** 50 notes written one at a time, without the frames: abbreviations, letters, phone
   calls, all-lowercase text.

## Limits

- **Synthetic.** The filler is repetitive and the notes are short. Real notes are longer, messier and
  carry identifiers this dataset does not score. Low error here does not show that a tool is safe on
  real records.
- **Generated frames flatter fine-tuned systems.** A model trained on `train` learns the style of the
  frames. Report `natural` next to `test`.
- **The 50 free-form notes were written by a language model,** and the label check was also done by one.
  No clinician reviewed either.
- **Clinical plausibility is not modelled.** Ages, histories and diagnoses can be odd together.
- **US surnames, English text.** Frequencies elsewhere differ.
- **One identifier type.** Only names are scored. Dates and record numbers are present but unlabelled.

## Intended use

Comparing de-identification tools, testing a tool before and after a change, and choosing a threshold
when both leaks and lost diagnoses matter.

## Not intended for

- Certifying a tool as HIPAA or GDPR compliant, or as safe for release of real records.
- Training a clinical model on medical facts.
- Use as the only evaluation of any system that handles patient data.

## Sources and licence

MIT. Surname counts are from the US Census Bureau (public domain). Condition terms were checked against
MeSH, courtesy of the US National Library of Medicine, which does not endorse this dataset.

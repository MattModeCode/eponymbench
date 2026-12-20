# Version 2 results

Written by `python -m eponymbench.v2.report`. The rules and pass marks are in
[PROTOCOL.md](../../data/v2/PROTOCOL.md), committed before training. Lower is better everywhere
except pairs solved. Fine-tuned rows show the mean of ten runs, then the lowest and highest run.

## Pass marks

### Small encoder, version 2: 12 of 21 met, mean of 10 runs

| Mark | Limit | Result | Verdict |
|---|---:|---:|---:|
| Names left in new generated notes | 1.0% | 9.7% | **Miss** |
| Names left in real emergency notes | 3.0% | 0.1% | Pass |
| Medical terms removed: disease | 5.0% | 0.9% | Pass |
| Medical terms removed: sign | 5.0% | 2.5% | Pass |
| Medical terms removed: anatomy | 5.0% | 4.1% | Pass |
| Medical terms removed: word | 5.0% | 0.6% | Pass |
| Medical terms removed: test or procedure | 5.0% | 1.1% | Pass |
| Medical terms removed: device or drug | 5.0% | 1.8% | Pass |
| DATE left in generated notes | 5.0% | 0.0% | Pass |
| CONTACT left in generated notes | 5.0% | 0.0% | Pass |
| ID left in generated notes | 5.0% | 0.0% | Pass |
| LOCATION left in generated notes | 5.0% | 0.7% | Pass |
| ORG left in generated notes | 5.0% | 46.5% | **Miss** |
| AGE left in generated notes | 5.0% | 27.1% | **Miss** |
| DATE left in real emergency notes | 5.0% | 5.9% | **Miss** |
| CONTACT left in real emergency notes | 5.0% | 6.1% | **Miss** |
| ORG left in real emergency notes | 5.0% | 27.5% | **Miss** |
| Version 1 test leak, no worse than version 1 | 0.1% | 2.3% | **Miss** |
| Version 1 test over, no worse than version 1 | 4.4% | 8.5% | **Miss** |
| Version 1 natural leak, no worse than version 1 | 4.8% | 13.2% | **Miss** |
| Version 1 natural over, no worse than version 1 | 28.0% | 8.3% | Pass |

### Qwen3-4B, version 2: 15 of 21 met, mean of 10 runs

| Mark | Limit | Result | Verdict |
|---|---:|---:|---:|
| Names left in new generated notes | 1.0% | 0.9% | Pass |
| Names left in real emergency notes | 3.0% | 1.6% | Pass |
| Medical terms removed: disease | 5.0% | 0.3% | Pass |
| Medical terms removed: sign | 5.0% | 0.5% | Pass |
| Medical terms removed: anatomy | 5.0% | 1.1% | Pass |
| Medical terms removed: word | 5.0% | 0.6% | Pass |
| Medical terms removed: test or procedure | 5.0% | 0.6% | Pass |
| Medical terms removed: device or drug | 5.0% | 1.0% | Pass |
| DATE left in generated notes | 5.0% | 0.5% | Pass |
| CONTACT left in generated notes | 5.0% | 0.0% | Pass |
| ID left in generated notes | 5.0% | 0.0% | Pass |
| LOCATION left in generated notes | 5.0% | 0.6% | Pass |
| ORG left in generated notes | 5.0% | 18.6% | **Miss** |
| AGE left in generated notes | 5.0% | 70.2% | **Miss** |
| DATE left in real emergency notes | 5.0% | 4.2% | Pass |
| CONTACT left in real emergency notes | 5.0% | 4.2% | Pass |
| ORG left in real emergency notes | 5.0% | 34.2% | **Miss** |
| Version 1 test leak, no worse than version 1 | 0.0% | 2.4% | **Miss** |
| Version 1 test over, no worse than version 1 | 5.6% | 0.8% | Pass |
| Version 1 natural leak, no worse than version 1 | 4.0% | 7.6% | **Miss** |
| Version 1 natural over, no worse than version 1 | 3.3% | 6.3% | **Miss** |

## The two mistakes, on three test sets

Names: 6,551 generated, 865 in case reports, 74 in real notes.
Medical terms: 1,269, 648 and 99.

| System | Names left: generated | Names left: case reports | Names left: real | Terms removed: generated | Terms removed: case reports | Terms removed: real |
|---|---:|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 9.7% (4.2 to 13.6) | 4.1% (1.4 to 6.8) | 0.1% (0.0 to 1.4) | 2.0% (0.7 to 4.5) | 0.4% (0.0 to 1.1) | 0.4% (0.0 to 1.0) |
| Qwen3-4B, version 2 | 0.9% (0.5 to 1.3) | 3.0% (1.6 to 5.7) | 1.6% (0.0 to 6.8) | 0.7% (0.2 to 2.0) | 0.2% (0.0 to 0.5) | 0.5% (0.0 to 1.0) |
| Presidio | 24.1% | 20.2% | 20.3% | 55.9% | 54.3% | 57.6% |
| Presidio + lexicon filter | 24.1% | 20.2% | 20.3% | 51.9% | 46.6% | 57.6% |
| Stanford de-identifier | 13.0% | 7.3% | 2.7% | 29.6% | 2.2% | 0.0% |
| Stanford + lexicon filter | 13.0% | 7.3% | 2.7% | 28.8% | 2.2% | 0.0% |
| RoBERTa i2b2 | 5.6% | 10.6% | 4.1% | 34.2% | 4.9% | 0.0% |
| OpenAI Privacy Filter | 23.8% | 56.1% | 21.6% | 21.4% | 2.2% | 1.0% |
| Qwen3-4B, prompted | 53.3% | 52.4% | 48.6% | 16.6% | 9.0% | 0.0% |
| Small encoder, version 1 | 3.8% | 5.9% | 2.7% | 22.1% | 5.9% | 2.0% |
| Qwen3-4B, version 1 | 1.9% | 1.8% | 4.1% | 45.5% | 26.9% | 52.5% |

![Rates per system](rates.png)

## Medical terms removed, by kind of clash

Anatomy was never trained on.

| System | Disease | Sign | Anatomy | Word | Test or procedure | Device or drug |
|---|---:|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 0.9% (0.0 to 2.8) | 2.5% (0.9 to 5.1) | 4.1% (1.9 to 9.2) | 0.6% (0.0 to 1.9) | 1.1% (0.0 to 2.7) | 1.8% (0.0 to 3.4) |
| Qwen3-4B, version 2 | 0.3% (0.0 to 1.0) | 0.5% (0.0 to 2.6) | 1.1% (0.0 to 2.2) | 0.6% (0.0 to 3.7) | 0.6% (0.0 to 1.3) | 1.0% (0.0 to 4.3) |
| Presidio | 63.9% | 64.1% | 64.2% | 4.9% | 60.9% | 64.1% |
| Presidio + lexicon filter | 46.2% | 64.1% | 64.2% | 4.9% | 60.9% | 64.1% |
| Stanford de-identifier | 21.5% | 43.6% | 38.9% | 6.2% | 28.9% | 40.2% |
| Stanford + lexicon filter | 19.4% | 41.0% | 38.9% | 6.2% | 28.9% | 40.2% |
| RoBERTa i2b2 | 28.1% | 39.3% | 41.9% | 1.9% | 44.9% | 44.4% |
| OpenAI Privacy Filter | 21.5% | 24.8% | 25.3% | 2.5% | 21.8% | 31.6% |
| Qwen3-4B, prompted | 15.6% | 23.1% | 19.2% | 2.5% | 19.6% | 18.8% |
| Small encoder, version 1 | 11.1% | 33.3% | 25.8% | 9.9% | 23.6% | 40.2% |
| Qwen3-4B, version 1 | 34.4% | 52.1% | 53.9% | 10.5% | 57.8% | 65.0% |

## Identifiers left in, generated notes

Systems built for names only are left out.

| System | Name | Date | Contact | ID | Location | ORG | AGE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 9.7% (4.2 to 13.6) | 0.0% (0.0 to 0.1) | 0.0% (0.0 to 0.0) | 0.0% (0.0 to 0.3) | 0.7% (0.0 to 2.2) | 46.5% (40.1 to 49.3) | 27.1% (0.9 to 79.9) |
| Qwen3-4B, version 2 | 0.9% (0.5 to 1.3) | 0.5% (0.0 to 1.0) | 0.0% (0.0 to 0.0) | 0.0% (0.0 to 0.0) | 0.6% (0.0 to 3.6) | 18.6% (3.1 to 34.8) | 70.2% (5.1 to 86.9) |
| Presidio | 24.1% | 17.3% | 46.2% | 82.2% | 42.6% | 95.4% | 91.6% |
| Presidio + lexicon filter | 24.1% | 17.3% | 46.2% | 82.2% | 42.6% | 95.4% | 91.6% |
| Stanford de-identifier | 13.0% | 1.6% | 26.1% | 1.8% | 11.3% | 48.8% | 96.3% |
| Stanford + lexicon filter | 13.0% | 1.6% | 26.1% | 1.8% | 11.3% | 48.8% | 96.3% |
| RoBERTa i2b2 | 5.6% | 2.0% | 35.4% | 0.1% | 3.7% | 22.0% | 3.3% |
| OpenAI Privacy Filter | 23.8% | 23.1% | 1.4% | 16.7% | 46.6% | 79.3% | 90.2% |

## Identifiers left in, real emergency notes

Types with fewer than 30 examples are shown but not judged: name 74, date 160, contact 33, location 9, org 60.

| System | Name | Date | Contact | Location | ORG |
|---|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 0.1% (0.0 to 1.4) | 5.9% (4.4 to 8.1) | 6.1% (6.1 to 6.1) | 33.3% (11.1 to 55.6) | 27.5% (16.7 to 38.3) |
| Qwen3-4B, version 2 | 1.6% (0.0 to 6.8) | 4.2% (1.9 to 7.5) | 4.2% (0.0 to 6.1) | 16.7% (0.0 to 44.4) | 34.2% (16.7 to 48.3) |
| Presidio | 20.3% | 53.8% | 48.5% | 22.2% | 90.0% |
| Presidio + lexicon filter | 20.3% | 53.8% | 48.5% | 22.2% | 90.0% |
| Stanford de-identifier | 2.7% | 2.5% | 9.1% | 22.2% | 5.0% |
| Stanford + lexicon filter | 2.7% | 2.5% | 9.1% | 22.2% | 5.0% |
| RoBERTa i2b2 | 4.1% | 5.6% | 9.1% | 11.1% | 25.0% |
| OpenAI Privacy Filter | 21.6% | 60.0% | 33.3% | 100.0% | 93.3% |

## Why they fail

A clash name is a person whose surname is also a medical term. Pairs solved means the same opening
sentence was handled correctly both for the person and for the term (higher is better). Other words
removed is the share of ordinary words lost.

| System | Clash names left | Ordinary names left | Terms removed, new sentences | Terms removed, known sentences | Pairs solved | Other words removed, real notes |
|---|---:|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 2.5% (1.6 to 3.0) | 1.7% (1.2 to 2.6) | 1.9% (0.2 to 4.8) | 0.4% (0.0 to 1.5) | 97.5% (92.4 to 99.5) | 0.2% (0.2 to 0.4) |
| Qwen3-4B, version 2 | 1.6% (1.1 to 2.8) | 0.9% (0.2 to 1.7) | 0.8% (0.0 to 2.4) | 0.3% (0.0 to 1.5) | 97.8% (95.9 to 98.9) | 0.2% (0.1 to 0.2) |
| Presidio | 21.4% | 18.8% | 53.2% | 52.1% | 1.6% | 5.1% |
| Presidio + lexicon filter | 21.4% | 18.8% | 48.8% | 45.0% | 1.6% | 5.1% |
| Stanford de-identifier | 15.4% | 16.2% | 29.0% | 22.0% | 26.3% | 0.3% |
| Stanford + lexicon filter | 15.4% | 16.2% | 27.8% | 21.3% | 26.3% | 0.3% |
| RoBERTa i2b2 | 12.3% | 8.7% | 36.3% | 24.9% | 13.6% | 0.2% |
| OpenAI Privacy Filter | 34.4% | 30.7% | 22.0% | 17.4% | 14.4% | 0.4% |
| Qwen3-4B, prompted | 48.5% | 42.0% | 17.5% | 13.3% | 3.8% | 0.2% |
| Small encoder, version 1 | 4.3% | 0.8% | 22.0% | 18.9% | 77.5% | 0.4% |
| Qwen3-4B, version 1 | 2.1% | 0.4% | 44.8% | 39.0% | 19.2% | 1.3% |

## Wordings missing from training

Share of identifiers left in. The part in bold is the one that should go. Each row counts all ten runs.

| Wording | Mentions | Small encoder, version 2 | Qwen3-4B, version 2 |
|---|---:|---:|---:|
| Any questions, page **Fox**. | 638 | 70.3% | 0.1% |
| His mother died at **94**. | 186 | 31.2% | 80.8% |
| Amy Fox, **Elm Hospital**, 3 May 2024 | 651 | 49.3% | 25.5% |
| Was an inpatient at **Elm Hospital** until May 3. | 176 | 37.8% | 4.5% |
| NAME, every other wording | 5913 | 3.2% | 0.9% |
| AGE, every other wording | 28 | 0.0% | 0.0% |
| ORG, every other wording | 128 | 44.1% | 3.3% |

## Version 1 test set

| System | Test leak | Test over | Natural leak | Natural over |
|---|---:|---:|---:|---:|
| Small encoder, version 2 | 2.3% (0.7 to 5.6) | 8.5% (2.4 to 12.7) | 13.2% (8.0 to 20.0) | 8.3% (0.0 to 16.7) |
| Qwen3-4B, version 2 | 2.4% (0.2 to 5.3) | 0.8% (0.0 to 3.6) | 7.6% (0.0 to 16.0) | 6.3% (0.0 to 13.3) |

## With the cut-off chosen on validation notes

Version 1's rule: the least over-scrubbing with at most 1% of names leaked.

| Model | Runs with a valid cut-off | Cut-offs | Names left, generated | Terms removed, generated | Names left, real | Terms removed, real |
|---|---:|---:|---:|---:|---:|---:|
| Small encoder, version 2 | 10 of 10 | 0.003 to 0.985 | 5.4% | 4.9% | 0.0% | 2.8% |
| Qwen3-4B, version 2 | 10 of 10 | 0.013 to 0.993 | 0.9% | 1.3% | 3.0% | 0.8% |

## Sentences that fail most often

### Small encoder, version 2: names left in

| Sentence | Seen in training | Failed |
|---|---:|---:|
| {E} / {last} on nights. | no | 64.4% |
| Bed {bed}: {E}. Comfortable. | no | 28.7% |
| {first} {E}, {age}. {P}. | no | 10.3% |
| Transferred {E} from the ward at {time}. | yes | 9.0% |
| PT: {E} | yes | 5.0% |
| {E}, {first}. {P} documented. | yes | 4.8% |
| Contacted {E} with the results; {he} will come back if things get worse. | no | 4.6% |
| Author: {dfirst} {E}, NP | no | 4.0% |
| Interpreter: {nfirst} {E}. | yes | 4.0% |
| Signed off by {E}. Summary: {P}. | no | 3.6% |

### Small encoder, version 2: terms removed

| Sentence | Seen in training | Failed |
|---|---:|---:|
| Went home with {P}. | no | 30.0% |
| {C} +ve on the left, -ve on the right. | no | 30.0% |
| Biopsy taken from {P}. | no | 26.0% |
| Small lesion near {P}. | no | 19.3% |
| {P} recorded at {time}. | yes | 15.0% |
| {P} positive on the right. | yes | 13.3% |
| {P} on admission as charted. | yes | 10.0% |
| The mass lies close to {P}. | no | 9.4% |
| {X} came up at the meeting. | no | 8.9% |
| {P} well seen on MRI. | no | 6.7% |

### Qwen3-4B, version 2: names left in

| Sentence | Seen in training | Failed |
|---|---:|---:|
| {E} / {last} on nights. | no | 51.9% |
| Transferred {E} from the ward at {time}. | yes | 9.0% |
| Bed {bed}: {E}. Comfortable. | no | 7.9% |
| PT: {E} | yes | 7.5% |
| Interpreter: {nfirst} {E}. | yes | 7.0% |
| Name: {first} {E} | yes | 5.8% |
| {E} settled overnight and slept well. | yes | 4.3% |
| Re: {first} {E} | no | 3.1% |
| {X} again today. | yes | 2.0% |
| Where are we with {X}? | no | 2.0% |

### Qwen3-4B, version 2: terms removed

| Sentence | Seen in training | Failed |
|---|---:|---:|
| {P} draining clear fluid. | yes | 20.0% |
| Problem with {X} this morning. | yes | 10.0% |
| Surgical plan depends on {X}. | no | 7.5% |
| Went home with {P}. | no | 6.7% |
| {P} went smoothly, blood loss minimal. | no | 6.0% |
| {X} came up at the meeting. | no | 4.5% |
| {P} since last week. | yes | 4.0% |
| Tenderness over {P}. | no | 2.7% |
| Left a message about {X}. | no | 2.2% |
| Where are we with {X}? | no | 2.0% |

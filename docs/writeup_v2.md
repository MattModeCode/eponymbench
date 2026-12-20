# Version 2: does it generalize?

Version 1 showed that a small fine-tuned model can tell Mr. Graves from Graves disease. It knew 60 words,
removed only names, and was never tried on a real note. Version 2 tests the same idea on more clashes,
every identifier and real notes, against limits fixed before training.

**Short answer:** for names and medical terms, mostly yes. As a general de-identifier, no.

## Method

**Clashes.** 406 pairs of a surname and a medical term, of six kinds: diseases, signs, tests and procedures,
devices and drugs, anatomy, and everyday words such as "brown". Anatomy was kept out of training, to see
whether a model learns the idea or only the kinds it was shown.

**Training notes.** 7,443 in total: 4,318 generated, 1,125 passages from open case reports with made-up
people written in, and 2,000 synthetic records from Nemotron-PII.

**Test notes.** 3,607 generated, 564 from case reports, and 712 real emergency notes from eCREAM. The test
uses surnames, towns, hospitals and 90 sentence patterns that training never did. The real notes were
used for testing only. Their authors translated them from Italian and had already replaced the names.

**Models.** The same two as before, Qwen3-4B with QLoRA and the Stanford encoder with LoRA. Each was trained
ten times with different seeds, and the results below are means of the ten.

**Pass marks.** 21 limits were [committed](../data/v2/PROTOCOL.md) before training. Text counts as removed
when the model gives it at least a 50% chance of being an identifier. That cut-off was not tuned.

## Results

| System | Names left, generated | Terms removed, generated | Names left, real | Terms removed, real | Pairs solved |
|---|---:|---:|---:|---:|---:|
| Qwen3-4B, version 2 | 0.9% | 0.7% | 1.6% | 0.5% | 97.8% |
| Small encoder, version 2 | 9.7% | 2.0% | 0.1% | 0.4% | 97.5% |
| Qwen3-4B, version 1 | 1.9% | 45.5% | 4.1% | 52.5% | 19.2% |
| Small encoder, version 1 | 3.8% | 22.1% | 2.7% | 2.0% | 77.5% |
| Qwen3-4B, prompted | 53.3% | 16.6% | 48.6% | 0.0% | 3.8% |
| Presidio | 24.1% | 55.9% | 20.3% | 57.6% | 1.6% |
| Stanford de-identifier | 13.0% | 29.6% | 2.7% | 0.0% | 26.3% |
| RoBERTa i2b2 | 5.6% | 34.2% | 4.1% | 0.0% | 13.6% |
| OpenAI Privacy Filter | 23.8% | 21.4% | 21.6% | 1.0% | 14.4% |

Lower is better, except for pairs solved. The full report adds the case reports, the two word-list filters and
the spread over the ten runs.

![Names left in and medical terms removed, per system](../reports/v2/rates.png)

**Qwen3-4B meets every name and medical-term mark.** It leaves 0.9% of names in the generated notes and 1.6%
in the real ones. It removes between 0.3% and 1.1% of medical terms, depending on the kind. Anatomy, which it
never trained on, is the 1.1%.

**Version 1 did not carry over.** On these notes its Qwen3-4B removes 45.5% of the medical terms and solves
19.2% of the matched pairs, after solving nearly all of them on its own test. With wider training, version 2
removes 0.7% and solves 97.8%.

**Public tools still cannot do both.** RoBERTa i2b2 leaves the fewest names in the generated notes among them,
5.6%, and deletes 34.2% of the medical terms. Presidio deletes 55.9%.

**On the real notes, a free tool is about as good for names.** The Stanford model leaves 2.7% of the names and
deletes no medical term. With 74 names, the gap to Qwen3-4B is about one name.

**The small encoder is uneven.** It leaves almost no names in the real notes, 0.1%, but 9.7% in the generated
ones. That is worse than version 1's 3.8%, although it now removes 2.0% of the medical terms and not 22.1%.

## What failed

Qwen3-4B meets 15 of the 21 marks and the small encoder 12.

| Missed mark | Limit | Qwen3-4B | Small encoder |
|---|---:|---:|---:|
| Names left, generated notes | 1.0% | met | 9.7% |
| Hospitals left, generated notes | 5.0% | 18.6% | 46.5% |
| Hospitals left, real notes | 5.0% | 34.2% | 27.5% |
| Ages of 90 and over left, generated notes | 5.0% | 70.2% | 27.1% |
| Dates left, real notes | 5.0% | met | 5.9% |
| Phone numbers and emails left, real notes | 5.0% | met | 6.1% |
| Names left, version 1 test | version 1's rate | 2.4% | 2.3% |
| Names left, version 1 free-form notes | version 1's rate | 7.6% | 13.2% |
| Medical terms removed, version 1 test | version 1's rate | met | 8.5% |
| Medical terms removed, version 1 free-form notes | version 1's rate | 6.3% | met |

**Most misses in the generated notes come from a few wordings that training never showed.**

| Wording | Qwen3-4B | Small encoder |
|---|---:|---:|
| Any questions, page **Fox**. | 0.1% | 70.3% |
| His mother died at **94**. | 80.8% | 31.2% |
| Amy Fox, **Elm Hospital**, 3 May 2024 | 25.5% | 49.3% |

Every missed age is in that one sentence. In the two age sentences it trained on, neither model missed any.
Version 1's test shows the same thing. Its own models had trained on notes built the same way. The new ones
had not, and they trip on lines such as "Nothing new on Merkel overnight."

Version 1 ended by saying that new sentences are harder than new words. Version 2 says it again, with more
data: 292 patterns were not enough.

**One run is not enough either.** Across the ten Qwen3-4B runs, ages left in range from 5.1% to 86.9%. A
single lucky run would have hidden the problem.

## Using it

- For clashes between names and medical terms, use Qwen3-4B version 2 at the 50% cut-off. Choosing the cut-off
  on validation notes, as version 1 advised, did not help: names left in the real notes went from 1.6% to 3.0%.
- For hospitals in real notes, the Stanford model is better. It leaves 5.0%.
- Do not release notes on the strength of either model. A person has to check them.

## Limits

- **The real set is small.** It has 74 names. Even a run with no misses is consistent with a true rate of almost
  5%. It has no ages over 89 and only 9 places.
- **The real notes are not raw records.** They were translated, and their names were replaced.
- **The test is not blind.** Samples and label lists of the real notes were read while the sentence patterns were
  written.
- **The generated training and test notes have the same author,** so those rates flatter the new models.
- **The causes above were found after seeing the test results.** Nothing was retrained because of them. A fix would
  need new test sentences to be judged fairly.
- **No clinician was involved.** English only.

## Next

Many more ways of writing hospitals and ages, written by someone else, with new test notes. The
[full report](../reports/v2/results.md) has every run and every identifier type.

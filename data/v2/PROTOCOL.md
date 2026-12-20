# Version 2 protocol

Written and committed before any version 2 model was trained. Nothing below changes afterwards. If
something has to, the change and the reason go in a dated note at the end.

## Question

Can one small model remove every identifier from English clinical notes and still keep medical terms
that look like names, for clashes, sentences and real notes it has not seen?

## Test sets

| Set | Notes | Where it comes from |
| --- | ---: | --- |
| Generated | 3,607 | Seeded generator, with surnames, people, towns and hospitals unseen in training |
| Case reports | 564 | Open case reports (CC BY) with made-up people written in |
| Real emergency notes | 712 | eCREAM (CC BY 4.0), translated from Italian, names already replaced by its authors |
| Version 1 | 698 | The version 1 test and free-form notes, unchanged |

Validation has 865 notes (626 generated, 239 from case reports).

- Clash surnames are split, so a test surname is never a labelled clash in training. Surnames used by
  version 1 keep the split they had.
- Anatomy clashes (circle of Willis, loop of Henle) are never trained on. They show whether the model
  learned the idea or only the kinds it was shown.
- 90 of the 292 clash, person and identifier patterns appear only in test notes. At least half of
  the test choices come from them.
- No real emergency note is used for training or for choosing anything.

## Scoring

- A mention is removed when the model's total probability over all identifier labels is at least 0.5.
  The label itself does not matter. This is version 1's headline threshold and it is not tuned.
- An identifier leaks if any letter or digit of it stays. A medical term is wrongly removed if any
  letter of it goes.
- Version 1's validation rule (least over-scrubbing with at most 1% of names leaked) is also
  reported, but pass or fail is always judged at 0.5.
- In the real notes, family words ("son-in-law"), bare years and weekdays are not counted. HIPAA's
  Safe Harbor list does not include them.

## Runs

One trial run of each model, judged on validation notes only, to find faults and settle the number of
epochs. Then ten runs of each with seeds 1 to 10. All ten are reported.

## Pass marks, judged on the mean of the ten runs

| Mark | Limit |
| --- | ---: |
| Names left in new generated notes | 1% |
| Names left in real emergency notes | 3% |
| Medical terms wrongly removed, for each of the six kinds | 5% |
| Every other identifier type with at least 30 examples, per set | 5% |
| Version 1 test and free-form rates | No higher than version 1's five-run mean |

## Known weaknesses, stated in advance

- The real notes hold only 74 names, so one missed name is 1.4 points.
- The author read samples and the label lists of the real notes while writing the sentence patterns,
  so typing style such as "PPearson" and "Dr king" was imitated. The notes were not trained on, but
  the test is not blind.
- The generated notes and the test notes have the same author.
- Everyday test words such as "back" and "long" do occur, unlabelled, in training text.

## Notes

**2026-12-19, after the two trial runs and before the ten.** On validation notes both trials left 0.5%
of names in and removed no medical term, so the training settings stay as committed: three epochs for
the small encoder and one for Qwen3-4B. The first small-encoder trial crashed on notes longer than the
512 tokens it can read. Long notes are now cut at a sentence end, for this model and for the public
encoders. No test result of a version 2 model had been looked at. The public tools had already been run.

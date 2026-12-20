# Mr. Graves has Graves disease

A clinical de-identifier must delete the patient and keep the diagnosis. When both are the same word,
a tool can fail in two ways: it can leave a patient's surname in the record, or it can erase what the
patient has. EponymBench measures both failures on the same 60 words.

## Method

**Data.** 2,160 synthetic notes, 36 for each of 60 eponyms that are also US surnames, plus 50 free-form
notes written without the generator's sentence frames. The core is the ambiguous pair. Both halves say
"Discussed at handover: Graves." One goes on "He is eating well", the other "It was first diagnosed in
2006". Every name note has a twin with an ordinary surname of similar frequency, which shows whether a
miss is caused by the eponym or by the sentence.

**Split.** 18 eponyms and 14 of the 46 sentence frames appear only in the test set.

**Systems.** Four public tools as released. A filter, built from MeSH, that hands back a redacted eponym when
the words around it describe a condition. Two fine-tuned models: the Stanford encoder with LoRA and
Qwen3-4B with QLoRA. And Qwen3-4B with only a prompt, to show what the training added.

**Scoring.** A name leaks if any of its characters stays visible. A condition is over-scrubbed if any of
its characters is removed. Any label counts as a removal. Intervals are 95% bootstrap intervals
that resample eponyms. The threshold is 0.5 unless stated.

## Results

| System | Leak, generated | Over-scrub, generated | Leak, free-form | Over-scrub, free-form | Ambiguous pairs solved |
|---|---:|---:|---:|---:|---:|
| Presidio | 7.1% | 80.2% | 24.0% | 66.7% | 2.2% |
| Presidio + lexicon filter | 7.1% | 49.6% | 24.0% | 66.7% | 2.2% |
| Stanford de-identifier | 25.8% | 13.1% | 28.0% | 13.3% | 11.1% |
| Stanford + lexicon filter | 25.8% | 10.7% | 28.0% | 13.3% | 11.1% |
| RoBERTa i2b2 | 8.3% | 28.2% | 8.0% | 20.0% | 24.4% |
| OpenAI Privacy Filter | 16.7% | 38.9% | 52.0% | 20.0% | 8.9% |
| Qwen3-4B, prompted | 44.4% | 13.5% | 52.0% | 3.3% | 4.4% |
| Small encoder, fine-tuned | 0.4% | 2.4% | 8.0% | 30.0% | 100.0% |
| Qwen3-4B, QLoRA | 0.0% | 14.3% | 0.0% | 6.7% | 98.9% |

![Leak and over-scrub by system](../reports/rates.png)

**No public tool avoids both failures.** Presidio hides most names and erases 80.2% of the
diagnoses. The Stanford model keeps most diagnoses and leaks 25.8% of the names. None can tell the two
apart when the clue is in the next sentence: the best of them, RoBERTa i2b2, gets both halves right for
24.4% of the ambiguous pairs.

**Some tools miss a surname because it is a disease.** On matched notes, eponym surnames leak 11.6 points
more than ordinary ones with the Stanford model and 19.7 points more with the prompted Qwen3-4B. Presidio
and RoBERTa show no clear difference.

**A word list fixes the easy half.** The filter cuts Presidio's over-scrubbing from 80.2% to 49.6% with no
added leaks. All of that comes from notes with words such as "disease" or "PMH" beside the eponym. On
ambiguous pairs and on free-form notes it changes nothing.

**Fine-tuning works, and the generated test flatters it.** The small encoder looks almost solved on
generated notes, with 0.4% leak and 2.4% over-scrub. On free-form notes it leaks 8.0% and over-scrubs
30.0%. Qwen3-4B has the opposite profile. It over-scrubs 14.3% on generated notes, yet on free-form notes
it leaks nothing and over-scrubs 6.7%. The training did this: with only a
prompt, the same model leaks 44.4% on generated notes and 52.0% on free-form ones.

**New eponyms were not the hard part. New sentences were.** On familiar frames Qwen3-4B over-scrubs 0.0%
of conditions for eponyms it never saw. On held-out frames that rises to 25.0%. The worst frame, such as
"Patient: Graves, David. PMH: Graves, gout.", reaches 88.9%. When unsure, it deletes. A benchmark that held out only
the words would have missed this.

## Recommended threshold policy

> On validation notes written in your own house style, take the threshold with the least over-scrubbing
> among those that leak at most 1.0% of names. On a tie, take the lowest. If no threshold qualifies, do
> not release that tool's output without human review.

No public tool qualifies at any threshold. Both fine-tuned systems do, and at the chosen threshold neither
leaks a name on the test or free-form notes. The price on free-form notes is 13.3% of diagnoses for
Qwen3-4B and 60.0% for the small encoder. That gap is why the validation notes must look like the real
ones: here they were generated, and the small encoder's threshold did not carry over.

## Limits

- **Synthetic and short.** Real notes are longer and messier. None of these rates estimates performance on
  real records.
- **The free-form set is small.** Zero leaks in 25 names still allows a true rate of up to 13.7%.
- **No clinician was involved.** The free-form notes were written by a language model, and a language model
  did the 100-note label check. Clinical plausibility is not modelled.
- **The filter and the sentence frames have the same author,** so the filter's gain on generated notes is
  optimistic.
- **The threshold tie rule was changed after the first results.** The first version picked thresholds near
  1 for the fine-tuned systems. The policy numbers are therefore an illustration, not a clean test.
- **Privacy Filter** is scored from its word probabilities, without its own span decoder. **Presidio** gives
  every spaCy entity the same score, so its threshold cannot really be tuned.
- **One training run per model,** so run-to-run variation is not measured.

## Related work

Eponym errors are a known problem. Kushida et al. [1] describe them, and Lehmann and Werthebach [2] report
how many eponyms each tool destroys in synthetic German notes. Xiao et al. [3] study names that are also words, and
Pham et al. [4] test language models on ambiguous names. Zhang et al. [5] meet the same problem with
mathematicians in tutoring transcripts. EponymBench adds English minimal pairs scored for both failures
at once, controls matched on surname frequency, and held-out words and sentences.

1. Kushida et al. Strategies for de-identification and anonymization of electronic health record data for
   use in multicenter research studies. *Med Care*, 2012.
2. Lehmann, Werthebach. Generating diverse and verified synthetic clinical notes with labels by
   construction. arXiv:2611.10789, 2026.
3. Xiao et al. In the name of fairness: assessing the bias in clinical record de-identification.
   arXiv:2305.11348, 2023.
4. Pham et al. Can large language models really recognize your name? arXiv:2505.14549, 2025.
5. Zhang et al. Redact or keep? A fully local AI cascade for educational dialogue de-identification.
   arXiv:2606.18372, 2026.

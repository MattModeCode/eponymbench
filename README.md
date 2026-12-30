<div align="center">
  <h1>EponymBench</h1>
  <p>A benchmark for clinical de-identification when patient names double as medical terms.</p>
  <p>
    <a href="docs/writeup_v2.md">Study</a> ·
    <a href="reports/v2/results.md">Results</a> ·
    <a href="data/v2/README.md">Dataset</a> ·
    <a href="data/v2/PROTOCOL.md">Protocol</a> ·
    <a href="https://huggingface.co/MattModeCode/eponymbench-adapters">Adapters</a>
  </p>
</div>

```diff
- Mr. Graves has Graves disease. Dr. Foley placed a Foley catheter.
+ Mr. [NAME] has Graves disease. Dr. [NAME] placed a Foley catheter.
```

The first *Graves* identifies a patient. The second names a disease. EponymBench measures both **leaks** (names left behind) and **over-scrubbing** (medical terms removed). A pair counts as solved only when the system handles both uses correctly.

## Reproduce the results

With [uv](https://docs.astral.sh/uv/) and Python 3.12 or later, rebuild the version 2 report from published predictions on a CPU.

```sh
git clone https://github.com/MattModeCode/eponymbench
cd eponymbench
uv run python -m eponymbench.v2.report
```

## Version 2 results

The benchmark covers 406 ambiguous terms across six categories. It tests generated notes, published case reports and 712 translated emergency notes. Each version 2 model row averages ten training runs.

![Names left in and medical terms removed, per system](reports/v2/rates.png)

<details>
<summary>Compare all nine systems</summary>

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

Lower is better, except for pairs solved: the share of matched sentences where the person goes and the term
stays. The real notes are [eCREAM](https://huggingface.co/datasets/CLEF-eHealth/eCREAM-de_identification-EN)
records, translated from Italian, with names already replaced by their authors. They hold only 74 names, so one
missed name is worth more than a point. They were never trained on.

</details>

Qwen3-4B solved **97.8%** of matched pairs with the version 2 adapter, up from **19.2%** with the version 1 adapter. On generated notes, the proportion of medical terms it removed fell from 45.5% to 0.7%. The removal rate stayed at or below 1.1% in every medical category, including anatomy, which was absent from training.

> [!WARNING]
> These models are experimental. The best model met only 15 of 21 [predefined criteria](data/v2/PROTOCOL.md). The real notes contain just 74 replacement names. New wording can still expose identifiers. Review every output before sharing clinical text.

<details>
<summary>Failure cases and missed criteria</summary>

The [pass marks](data/v2/PROTOCOL.md) were fixed before training. Qwen3-4B meets 15 of 21 and
the small encoder 12. Qwen3-4B misses these:

- **Hospital names:** 18.6% stay in the generated notes and 34.2% in the real ones.
- **Ages of 90 and over:** 70.2% stay. All of those are in one sentence it never trained on, "His mother died at 94."
- **Version 1's notes:** it leaves 2.4% of the names in that test and 7.6% in the free-form notes, where version 1's
  model left 0.0% and 4.0%. It also removes 6.3% of the free-form terms, up from 3.3%.

</details>

## Use the model

From the checkout, download the version 2 adapter.

```sh
uv run hf download MattModeCode/eponymbench-adapters --include 'qwen_lora_v2/final/*' --local-dir checkpoints
```

```python
from eponymbench.tagger import load_tuned

note = "Mr. Graves has Graves disease. Seen by Dr. Foley, who placed a Foley catheter."
for span in reversed(load_tuned("qwen_lora_v2")(note)):
    if span.score >= 0.5:
        note = f"{note[: span.start]}[{span.label}]{note[span.end :]}"
print(note)
```

Run it with `uv run python`. `encoder_lora_v2` is the small model and needs no GPU. **A person must still check
the output before any real note is shared.**

## Training

[Rebuild the source data](data/v2/README.md#rebuild) before running `./scripts/train_v2.sh`. All 20 training runs took about 10 hours on an M5 Pro.

## Version 1

The original benchmark scores names across 60 eponyms in short generated notes and 50 free-form notes. See the [paper](docs/writeup.pdf), [results](reports/results.md) and [failure examples](reports/failures.md).

<details>
<summary>Original results and interpretation</summary>

| System | Leak, generated | Over-scrub, generated | Leak, free-form | Over-scrub, free-form | Ambiguous pairs solved |
|---|---:|---:|---:|---:|---:|
| Presidio | 7.1% | 80.2% | 24.0% | 66.7% | 2.2% |
| Presidio + lexicon filter | 7.1% | 49.6% | 24.0% | 66.7% | 2.2% |
| Stanford de-identifier | 25.8% | 13.1% | 28.0% | 13.3% | 11.1% |
| Stanford + lexicon filter | 25.8% | 10.7% | 28.0% | 13.3% | 11.1% |
| RoBERTa i2b2 | 8.3% | 28.2% | 8.0% | 20.0% | 24.4% |
| OpenAI Privacy Filter | 16.7% | 38.9% | 52.0% | 20.0% | 8.9% |
| Qwen3-4B, prompted | 44.4% | 13.5% | 52.0% | 3.3% | 4.4% |
| Small encoder, fine-tuned (mean of 5 runs) | 0.1% | 4.4% | 4.8% | 28.0% | 100.0% |
| Qwen3-4B, QLoRA (mean of 5 runs) | 0.0% | 5.6% | 4.0% | 3.3% | 98.2% |

Lower is better, except in the last column. The generated notes use 18 eponyms that no fine-tuned system saw
in training. An ambiguous pair is solved when the person is hidden and the condition kept, although the two
notes differ only in the next sentence. [reports/results.md](reports/results.md) has the 95% intervals, every
training run and the full tables.

![Leak and over-scrub by system](reports/rates.png)

Solid markers for the fine-tuned models are the run whose weights are published.

### What it shows

- No public tool is safe on this problem. Presidio erases 80.2% of the diagnoses, and the Stanford model
  leaks 25.8% of the names.
- A word list from MeSH cuts Presidio's over-scrubbing to 49.6% without new leaks. It does nothing when the
  clue is in the next sentence.
- Fine-tuning helps a lot. Qwen3-4B leaks 44.4% of names in generated notes with only a prompt and 0.0%
  after training.
- Generated notes cannot separate the two fine-tuned models. Free-form notes can: the small encoder deletes
  28.0% of the diagnoses there and Qwen3-4B 3.3%.
- New sentences were harder than new eponyms. On familiar sentence frames no training run over-scrubs more
  than 0.9%. On unseen frames, runs range from 0.0% to 25.0%.

The two-page [write-up](docs/writeup.md) ([PDF](docs/writeup.pdf)) has the method, limits and a recommended threshold policy.
[reports/failures.md](reports/failures.md) has ten failures per system, grouped by cause.

</details>

<details>
<summary>Reproduce version 1 or add a system</summary>

### Get the table

You need [uv](https://docs.astral.sh/uv/). This scores the published predictions, with no GPU:

```bash
git clone https://github.com/MattModeCode/eponymbench && cd eponymbench && uv run eponymbench score
```

To rebuild the dataset and every prediction, run `./reproduce.sh`. It downloads the models, and a GPU or an
Apple silicon Mac is strongly advised. To do it on a free Colab T4, open
[the notebook](https://colab.research.google.com/github/MattModeCode/eponymbench/blob/main/notebooks/eponymbench_colab.ipynb).

### Commands

```bash
uv run eponymbench generate                            # write data/benchmark; same seed, same bytes
uv run eponymbench run --system stanford --limit 50    # smoke run
uv run eponymbench run --system stanford --fresh       # every note, ignoring saved predictions
uv run eponymbench score                               # write reports/
uv run python -m eponymbench.train qwen_lora           # fine-tune; resumes from its last checkpoint
uv run python -m eponymbench.train qwen_lora --seed 1  # an extra run, to measure variation
uv run pytest
```

`run` saves as it goes and resumes where it stopped. `score` leaves out any system that has not covered
every note. Settings are in [config.yaml](config.yaml).

### Add a system

Add one file, `src/eponymbench/systems/my_tool.py`:

```python
from . import Span


def load():
    def predict(text):
        return [Span(start=4, end=10, label="NAME", score=0.98)]

    return predict
```

Then run `uv run eponymbench run --system my_tool` and `uv run eponymbench score`. Return every span your
tool would remove, whatever it calls it. `score` is its confidence, or 1.0 if it has none.

</details>

## Data and weights

- Dataset and datasheet: [MattModeCode/eponymbench](https://huggingface.co/datasets/MattModeCode/eponymbench),
  the same files as [data/benchmark](data/benchmark).
- Version 2 notes: the `v2` configuration of the same dataset, and [data/v2](data/v2).
- LoRA adapters for both versions: [MattModeCode/eponymbench-adapters](https://huggingface.co/MattModeCode/eponymbench-adapters).

```bash
uv run hf download MattModeCode/eponymbench-adapters --include '*/final/*' --local-dir checkpoints
```

<details>
<summary>Repository layout</summary>

| Path | What it does |
|---|---|
| `data/sources/` | eponyms checked against MeSH and the US Census, matched control surnames, free-form notes |
| `src/eponymbench/templates.py`, `generate.py` | sentence frames and the seeded generator |
| `src/eponymbench/systems/` | one adapter per system |
| `src/eponymbench/lexicon.py` | the filter that hands back eponyms that read as conditions |
| `src/eponymbench/score.py`, `report.py` | matching, intervals, tables, charts, failure examples |
| `src/eponymbench/train.py`, `tagger.py` | LoRA fine-tuning and inference |
| `docs/label_audit.md` | the 100-note label check |
| `data/v2/`, `src/eponymbench/v2/` | version 2: data, locked pass marks, generator, scoring and report |

</details>

## Limits

Everything is in English, and no clinician reviewed any of it. Version 1's notes are invented and short, and its
free-form notes were written by a language model. Version 2's real notes are few. A good score here does not make
a tool safe for real records. The write-ups ([version 1](docs/writeup.md#limits), [version 2](docs/writeup_v2.md#limits))
and datasheets ([version 1](data/benchmark/README.md), [version 2](data/v2/README.md)) say more.

## Licence

[MIT](LICENSE) for the code, the generated notes and version 1's data. Version 2's outside sources keep their own licences,
listed in [data/v2](data/v2/README.md#sources). Condition names were checked against MeSH, courtesy of the US National Library
of Medicine, which does not endorse this project. Each model keeps its own licence.

# Version 2 results

Written by `python -m eponymbench.v2.report`. The rules and pass marks are in
[PROTOCOL.md](../../data/v2/PROTOCOL.md), committed before training. Lower is better everywhere
except pairs solved. Fine-tuned rows show the mean of ten runs, then the lowest and highest run.

## Pass marks


## The two mistakes, on three test sets

Names: 6,551 generated, 865 in case reports, 74 in real notes.
Medical terms: 1,269, 648 and 99.

| System | Names left: generated | Names left: case reports | Names left: real | Terms removed: generated | Terms removed: case reports | Terms removed: real |
|---|---:|---:|---:|---:|---:|---:|
| Presidio | 24.1% | 20.2% | 20.3% | 55.9% | 54.3% | 57.6% |
| Presidio + lexicon filter | 24.1% | 20.2% | 20.3% | 51.9% | 46.6% | 57.6% |

![Rates per system](rates.png)

## Medical terms removed, by kind of clash

Anatomy was never trained on.

| System | Disease | Sign | Anatomy | Word | Test or procedure | Device or drug |
|---|---:|---:|---:|---:|---:|---:|
| Presidio | 63.9% | 64.1% | 64.2% | 4.9% | 60.9% | 64.1% |
| Presidio + lexicon filter | 46.2% | 64.1% | 64.2% | 4.9% | 60.9% | 64.1% |

## Identifiers left in, generated notes

Systems built for names only are left out.

| System | Name | Date | Contact | ID | Location | ORG | AGE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Presidio | 24.1% | 17.3% | 46.2% | 82.2% | 42.6% | 95.4% | 91.6% |
| Presidio + lexicon filter | 24.1% | 17.3% | 46.2% | 82.2% | 42.6% | 95.4% | 91.6% |

## Identifiers left in, real emergency notes

Types with fewer than 30 examples are shown but not judged: name 74, date 160, contact 33, location 9, org 60.

| System | Name | Date | Contact | Location | ORG |
|---|---:|---:|---:|---:|---:|
| Presidio | 20.3% | 53.8% | 48.5% | 22.2% | 90.0% |
| Presidio + lexicon filter | 20.3% | 53.8% | 48.5% | 22.2% | 90.0% |

## Why they fail

A clash name is a person whose surname is also a medical term. Pairs solved means the same opening
sentence was handled correctly both for the person and for the term (higher is better). Other words
removed is the share of ordinary words lost.

| System | Clash names left | Ordinary names left | Terms removed, new sentences | Terms removed, known sentences | Pairs solved | Other words removed, real notes |
|---|---:|---:|---:|---:|---:|---:|
| Presidio | 21.4% | 18.8% | 53.2% | 52.1% | 1.6% | 5.1% |
| Presidio + lexicon filter | 21.4% | 18.8% | 48.8% | 45.0% | 1.6% | 5.1% |

## Version 1 test set

| System | Test leak | Test over | Natural leak | Natural over |
|---|---:|---:|---:|---:|
| Presidio | n/a | n/a | n/a | n/a |
| Presidio + lexicon filter | n/a | n/a | n/a | n/a |

## With the cut-off chosen on validation notes

Version 1's rule: the least over-scrubbing with at most 1% of names leaked.

| Model | Runs with a valid cut-off | Cut-offs | Names left, generated | Terms removed, generated | Names left, real | Terms removed, real |
|---|---:|---:|---:|---:|---:|---:|

## Sentences that fail most often


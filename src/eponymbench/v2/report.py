"""Build reports/v2 from saved predictions. No model or download needed.

python -m eponymbench.v2.report
"""

import json
import re
from collections import defaultdict
from functools import cache

from ..report import BLUE, GRID, INK, MUTED, NAMES, ORANGE, REPORTS, pct, plt, style, table
from ..score import failed
from .generate import KINDS, REMOVE
from .score import (
    AT,
    ENOUGH,
    collect,
    counts,
    measure,
    notes_of,
    pass_marks,
    read,
    validation_threshold,
    version_1_mean,
)

OUT = REPORTS / "v2"
TUNED = {"encoder_lora_v2": "Small encoder, version 2", "qwen_lora_v2": "Qwen3-4B, version 2"}
OTHERS = {k: v for k, v in NAMES.items() if k not in ("encoder_lora", "qwen_lora")}
OTHERS |= {"encoder_lora": "Small encoder, version 1", "qwen_lora": "Qwen3-4B, version 1"}
NAMES_ONLY = {"qwen_zero_shot", "encoder_lora", "qwen_lora"}
CLASHES = list(dict.fromkeys(KINDS.values()))
# wordings that only test notes use: the label they hold, and the text just before it
UNSEEN = {
    "Any questions, page **Fox**.": ("NAME", r"\bpage $"),
    "His mother died at **94**.": ("AGE", r"\bdied at $"),
    "Amy Fox, **Elm Hospital**, 3 May 2024": ("ORG", r"\n[^\n]+, $"),
    "Was an inpatient at **Elm Hospital** until May 3.": ("ORG", r"\binp\w+ at $"),
}
SET_NAMES = dict(
    generated="New generated notes", case="Case reports", ecream="Real emergency notes"
)


def runs(key):
    """A fine-tuned model is ten training runs; anything else is one system."""
    if key not in TUNED:
        return [key] if read(key, "ecream") is not None else []
    return [f"{key}-seed{i}" for i in range(1, 11) if read(f"{key}-seed{i}", "version1")]


measured = cache(measure)


def mean(key, at=AT):
    every = [measured(r, at) for r in runs(key)]
    return {k: sum(r[k] for r in every) / len(every) for k in every[0]}


def cell(key, what):
    """Mean, with the lowest and highest run for a model trained ten times."""
    values = [measured(r)[what] for r in runs(key) if what in measured(r)]
    if not values:
        return "n/a"
    shown = pct(sum(values) / len(values))
    return (
        f"{shown} ({pct(min(values))[:-1]} to {pct(max(values))[:-1]})"
        if len(values) > 1
        else shown
    )


def systems():
    return [k for k in (*TUNED, *OTHERS) if runs(k)]


def label(key):
    return TUNED.get(key) or OTHERS[key]


def grid(columns, keys=None):
    return table(
        ["System", *(title for title, _ in columns)],
        [[label(k), *(cell(k, what) for _, what in columns)] for k in keys or systems()],
    )


def marks_section(key):
    marks = pass_marks(mean(key), version_1_mean(key.removesuffix("_v2")))
    rows = [
        [name, pct(limit), pct(value), "Pass" if ok else "**Miss**"]
        for name, limit, value, ok in marks
    ]
    passed = sum(ok for *_, ok in marks)
    text = f"### {label(key)}: {passed} of {len(marks)} met, mean of {len(runs(key))} runs\n\n"
    return text + table(["Mark", "Limit", "Result", "Verdict"], rows)


def policy_section():
    rows = []
    for key in TUNED:
        every = [(r, validation_threshold(r)) for r in runs(key)]
        chosen = [(measure(r, at), at) for r, at in every if at is not None]
        if not chosen:
            continue
        average = lambda what: pct(sum(m[what] for m, _ in chosen) / len(chosen))  # noqa: E731, B023
        cuts = sorted(at for _, at in chosen)
        rows.append([label(key), f"{len(chosen)} of {len(every)}", f"{cuts[0]:.3f} to {cuts[-1]:.3f}",
                     *(average((p, w)) for p in ("generated", "ecream") for w in ("NAME", "terms"))])  # fmt: skip
    return table(["Model", "Runs with a valid cut-off", "Cut-offs", "Names left, generated",
                  "Terms removed, generated", "Names left, real", "Terms removed, real"], rows)  # fmt: skip


def worst_patterns(key, kind, n=10):
    """The sentences that fail most often over all runs of a model."""
    tally = defaultdict(list)
    for run in runs(key):
        for r, note in zip_rows(run):
            if r["kind"] == kind and r["target"]:
                tally[note["pattern"], note["held_out"]].append(failed(r, AT))
    worst = sorted(tally.items(), key=lambda kv: -sum(kv[1]) / len(kv[1]))[:n]
    return table(["Sentence", "Seen in training", "Failed"],
                 [[p.replace("|", "/"), "no" if held else "yes", pct(sum(v) / len(v))]
                  for (p, held), v in worst if sum(v)])  # fmt: skip


def unseen_wording(key):
    """How much of each identifier type's misses come from a few wordings absent from training."""
    tally = defaultdict(list)
    for run in runs(key):
        for r, note in zip_rows(run):
            before = note["text"][: r["start"]]
            where = [w for w, (label, cue) in UNSEEN.items()
                     if label == r["label"] and re.search(cue, before, re.I)]  # fmt: skip
            tally[where[0] if where else f"{r['label']}, every other wording"].append(failed(r, AT))
    rows = [*UNSEEN, *(f"{k}, every other wording" for k in ("NAME", "AGE", "ORG"))]
    n = len(runs(key))
    return [(w, len(tally[w]) // n, pct(sum(tally[w]) / len(tally[w]))) for w in rows]


def unseen_section(keys):
    columns = [unseen_wording(k) for k in keys]
    return table(
        ["Wording", "Mentions", *(label(k) for k in keys)],
        [
            [same[0][0], same[0][1], *(rate for *_, rate in same)]
            for same in zip(*columns, strict=True)
        ],
    )


def zip_rows(run):
    notes = {n["id"]: n for n in notes_of("generated")}
    return [(r, notes[r["note"]]) for r in collect(notes.values(), read(run, "generated"))]


def plot(path):
    """Both mistakes per system and test set. Hollow markers are single runs."""
    keys = systems()[::-1]
    fig, axes = plt.subplots(1, 3, figsize=(12, 0.55 * len(keys) + 1.6), sharey=True)
    for ax, (part, title) in zip(axes, SET_NAMES.items(), strict=True):
        for what, color, text, offset in (
            ("NAME", BLUE, "Names left in", 0.15),
            ("terms", ORANGE, "Medical terms removed", -0.15),
        ):
            for y, key in enumerate(keys):
                values = [100 * measured(r)[part, what] for r in runs(key)]
                if len(values) > 1:
                    ax.plot(values, [y + offset * 2.2] * len(values), "o", color="none", mec=color,
                            ms=5, mew=1.2, alpha=0.7)  # fmt: skip
                ax.plot(sum(values) / len(values), y + offset, "o", color=color, ms=8, mec="white",
                        mew=1.5, label=text if y == 0 else None)  # fmt: skip
        style(ax)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_xlim(-3, 103)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.set_xlabel("% of mentions, lower is better", color=MUTED, fontsize=9)
    axes[0].set_yticks(range(len(keys)), [label(k) for k in keys], color=INK)
    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(plt.Line2D([], [], ls="", marker="o", mfc="none", mec=MUTED, ms=5, mew=1.2))
    fig.legend(handles, [*labels, "Single training runs"], loc="upper left", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tuned = [k for k in TUNED if runs(k)]
    sizes = {p: counts(p) for p in SET_NAMES}
    n = lambda part, what: f"{sizes[part][what]:,}"  # noqa: E731
    both = [(f"{what}: {t}", (p, k)) for what, k in (("Names left", "NAME"), ("Terms removed", "terms"))
            for p, t in (("generated", "generated"), ("case", "case reports"), ("ecream", "real"))]  # fmt: skip
    text = f"""# Version 2 results

Written by `python -m eponymbench.v2.report`. The rules and pass marks are in
[PROTOCOL.md](../../data/v2/PROTOCOL.md), committed before training. Lower is better everywhere
except pairs solved. Fine-tuned rows show the mean of ten runs, then the lowest and highest run.

## Pass marks

{chr(10).join(marks_section(k) for k in tuned)}
## The two mistakes, on three test sets

Names: {n("generated", "NAME")} generated, {n("case", "NAME")} in case reports, {n("ecream", "NAME")} in real notes.
Medical terms: {n("generated", "CLINICAL")}, {n("case", "CLINICAL")} and {n("ecream", "CLINICAL")}.

{grid(both)}
![Rates per system](rates.png)

## Medical terms removed, by kind of clash

Anatomy was never trained on.

{grid([(c.capitalize(), ("generated", c)) for c in CLASHES])}
## Identifiers left in, generated notes

Systems built for names only are left out.

{grid([(x.capitalize() if len(x) > 3 else x, ("generated", x)) for x in REMOVE], [k for k in systems() if k not in NAMES_ONLY])}
## Identifiers left in, real emergency notes

Types with fewer than {ENOUGH} examples are shown but not judged: {", ".join(f"{k.lower()} {v}" for k, v in sizes["ecream"].items() if k != "CLINICAL" and v)}.

{grid([(x.capitalize() if len(x) > 3 else x, ("ecream", x)) for x in REMOVE if sizes["ecream"][x]], [k for k in systems() if k not in NAMES_ONLY])}
## Why they fail

A clash name is a person whose surname is also a medical term. Pairs solved means the same opening
sentence was handled correctly both for the person and for the term (higher is better). Other words
removed is the share of ordinary words lost.

{grid([("Clash names left", ("generated", "clash names")), ("Ordinary names left", ("generated", "ordinary names")),
       ("Terms removed, new sentences", ("generated", "new sentences")), ("Terms removed, known sentences", ("generated", "known sentences")),
       ("Pairs solved", ("generated", "pairs")), ("Other words removed, real notes", ("ecream", "words"))])}
## Wordings missing from training

Share of identifiers left in. The part in bold is the one that should go. Each row counts all ten runs.

{unseen_section(tuned)}
## Version 1 test set

{grid([(k.capitalize(), ("version1", k)) for k in ("test leak", "test over", "natural leak", "natural over")], tuned)}
## With the cut-off chosen on validation notes

Version 1's rule: the least over-scrubbing with at most 1% of names leaked.

{policy_section()}
## Sentences that fail most often

{chr(10).join(f"### {label(k)}: {t}{chr(10)}{chr(10)}{worst_patterns(k, kind)}" for k in tuned for kind, t in (("leak", "names left in"), ("over", "terms removed")))}"""  # fmt: skip
    (OUT / "results.md").write_text(text)
    plot(OUT / "rates.png")
    every = {r: {" / ".join(k): round(v, 4) for k, v in measured(r).items()}
             for key in systems() for r in runs(key)}  # fmt: skip
    (OUT / "runs.json").write_text(json.dumps(every, indent=1) + "\n")
    print(f"Wrote {OUT} from {sum(len(runs(k)) for k in systems())} sets of predictions")


if __name__ == "__main__":
    main()

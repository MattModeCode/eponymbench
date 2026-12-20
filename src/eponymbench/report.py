"""Build reports/ from the saved predictions: tables, curves and failure examples."""

import json
import os
from collections import defaultdict

os.environ["MPLBACKEND"] = "Agg"  # notebooks export a backend this environment does not have
import matplotlib.pyplot as plt

from . import ROOT, load_config, score
from .cli import PREDICTIONS, REPLICATES, load_notes
from .generate import read_jsonl

REPORTS = ROOT / "reports"
NAMES = {
    "presidio": "Presidio",
    "presidio_lexicon": "Presidio + lexicon filter",
    "stanford": "Stanford de-identifier",
    "stanford_lexicon": "Stanford + lexicon filter",
    "roberta_i2b2": "RoBERTa i2b2",
    "privacy_filter": "OpenAI Privacy Filter",
    "qwen_zero_shot": "Qwen3-4B, prompted",
    "encoder_lora": "Small encoder, fine-tuned",
    "qwen_lora": "Qwen3-4B, QLoRA",
}
TUNED = {"encoder_lora", "qwen_lora"}
INK, MUTED, GRID, BLUE, ORANGE, AQUA = (
    *("#191919", "#666666", "#e4e4e4", "#257de0", "#f47230", "#00b894"),
)


def subset(rows, **match):
    return [r for r in rows if all(r[k] == v for k, v in match.items())]


def leaks(rows):
    return [r for r in rows if r["kind"] == score.LEAK and not r["control"]]


def controls(rows):
    return [r for r in rows if r["control"]]


def overs(rows):
    return [r for r in rows if r["kind"] == score.OVER]


def pct(value):
    return "n/a" if value != value else f"{100 * value:.1f}%"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|---" + "|---:" * (len(header) - 1) + "|"]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


class Report:
    def __init__(self):
        config = load_config()
        self.samples, self.at = config["bootstrap_samples"], config["default_threshold"]
        self.max_leak = config["max_leak"]
        self.notes = load_notes()
        self.rows = {}
        for path in PREDICTIONS.glob("*.jsonl"):
            spans = {r["id"]: r["spans"] for r in read_jsonl(path)}
            if len(spans) < len(self.notes):
                print(f"Skipping {path.stem}: {len(spans)} of {len(self.notes)} notes")
                continue
            self.rows[path.stem] = score.collect(self.notes, spans)
        held_out = [n for n in self.notes if n["split"] in ("test", "natural")]
        self.extra_runs = defaultdict(dict)
        for path in sorted(REPLICATES.glob("*-seed*.jsonl")):
            system, seed = path.stem.split("-seed")
            spans = {r["id"]: r["spans"] for r in read_jsonl(path)}
            self.extra_runs[system][f"seed {seed}"] = score.collect(held_out, spans)
        order = list(NAMES)
        self.systems = sorted(
            self.rows, key=lambda s: (order.index(s) if s in order else len(order), s)
        )

    def name(self, system):
        return NAMES.get(system, system)

    def with_ci(self, rows, at=None, minus=None):
        if not rows:
            return "n/a"
        at = at or self.at
        low, high = score.interval(rows, at, self.samples, minus)
        value = score.rate(rows, at) - (score.rate(minus, at) if minus else 0)
        if minus:
            return f"{100 * value:+.1f} pts [{100 * low:+.1f}, {100 * high:+.1f}]"
        return f"{pct(value)} [{pct(low)}, {pct(high)}]"

    def per_system(self, header, cells):
        return table(["System", *header], [[self.name(s), *cells(s)] for s in self.systems])

    def headline(self, split):
        def cells(s):
            rows = subset(self.rows[s], split=split)
            paired = [r for r in leaks(rows) if r["context"] in ("name", "ambiguous")]
            return [
                self.with_ci(leaks(rows)),
                self.with_ci(overs(rows)),
                pct(score.rate(controls(rows), self.at)),
                self.with_ci(paired, minus=controls(rows)),
                pct(score.pairs_solved(rows, self.at)),
            ]

        header = ["Leak", "Over-scrub", "Control leak", "Collision penalty", "Pairs solved"]
        return self.per_system(header, cells)

    def natural(self):
        def cells(s):
            rows = subset(self.rows[s], split="natural")
            return [self.with_ci(leaks(rows)), self.with_ci(overs(rows))]

        return self.per_system(["Leak", "Over-scrub"], cells)

    def training_runs(self):
        """The published run of each fine-tuned system next to runs with other seeds."""
        body = []
        for s in filter(TUNED.__contains__, self.systems):
            runs = {"published run": self.rows[s], **self.extra_runs[s]}
            rates = {}
            for run, rows in runs.items():
                test, natural = (subset(rows, split=x) for x in ("test", "natural"))
                picked = [
                    *(leaks(test), overs(test), overs(subset(test, held_out_frame=False))),
                    *(overs(subset(test, held_out_frame=True)), leaks(natural), overs(natural)),
                ]
                rates[run] = [score.rate(rows, self.at) for rows in picked]
                rates[run].append(score.pairs_solved(test, self.at))
                body.append([f"{self.name(s)}, {run}", *map(pct, rates[run])])
            columns = list(zip(*rates.values(), strict=True))
            body.append([f"**{self.name(s)}, mean**", *(pct(sum(c) / len(c)) for c in columns)])
        header = [
            *("Training run", "Leak", "Over-scrub", "Over-scrub, familiar frames"),
            *("Over-scrub, held-out frames", "Free-form leak", "Free-form over-scrub"),
            "Pairs solved",
        ]
        return table(header, body)

    def by_context(self):
        groups = [
            *(("name", leaks), ("disease", overs), ("ambiguous", leaks), ("ambiguous", overs)),
            *(("collision", leaks), ("collision", overs)),
        ]
        header = [
            *("Name cue: leak", "Disease cue: over-scrub", "Ambiguous: leak"),
            *("Ambiguous: over-scrub", "Same note: leak", "Same note: over-scrub"),
        ]

        def cells(s):
            rows = subset(self.rows[s], split="test")
            return [pct(score.rate(pick(subset(rows, context=c)), self.at)) for c, pick in groups]

        return self.per_system(header, cells)

    def by_frame(self):
        def cells(s):
            rows = subset(self.rows[s], split="test")
            seen, held = (subset(rows, held_out_frame=h) for h in (False, True))
            return [
                pct(score.rate(pick(group), self.at))
                for pick in (leaks, overs)
                for group in (seen, held)
            ]

        header = [
            *("Leak, familiar frames", "Leak, held-out frames"),
            *("Over-scrub, familiar frames", "Over-scrub, held-out frames"),
        ]
        return self.per_system(header, cells)

    def by_held_out_frame(self):
        def cell(s, frame):
            rows = [r for r in self.rows[s] if r["frame"] == frame and r["split"] == "test"]
            return " / ".join(
                pct(score.rate(pick(rows), self.at)) if pick(rows) else "-"
                for pick in (leaks, overs)
            )

        frames = sorted(
            {r["frame"] for r in self.rows[self.systems[0]] if r["held_out_frame"]} - {None}
        )
        header = ["Frame", *map(self.name, self.systems)]
        return table(header, [[f, *(cell(s, f) for s in self.systems)] for f in frames])

    def by_surname(self, field, values, pick):
        def cells(s):
            rows = [r for r in self.rows[s] if r["split"] != "natural"]
            if s in TUNED:
                rows = subset(rows, split="test")
            return [pct(score.rate(pick(subset(rows, **{field: v})), self.at)) for v in values]

        return self.per_system([v.replace("_", " ") for v in values], cells)

    def policy(self):
        """Choose each threshold on validation notes, then apply it unchanged elsewhere."""

        def cells(s):
            validation = subset(self.rows[s], split="validation", control=False)
            at = score.choose_threshold(validation, self.max_leak)
            if at is None:
                return ["none", "n/a", "n/a", "n/a", "n/a"]
            test, natural = (subset(self.rows[s], split=x) for x in ("test", "natural"))
            return [
                f"{at:.3f}",
                *(pct(score.rate(pick(r), at)) for r in (test, natural) for pick in (leaks, overs)),
            ]

        header = [
            *("Threshold", "Test leak", "Test over-scrub"),
            *("Free-form leak", "Free-form over-scrub"),
        ]
        return self.per_system(header, cells)

    def by_eponym(self):
        eponyms = sorted({n["eponym"] for n in self.notes if n["split"] == "test"})

        def cell(s, e):
            rows = subset(self.rows[s], split="test", eponym=e)
            a, b = (100 * score.rate(pick(rows), self.at) for pick in (leaks, overs))
            return f"{a:.0f} / {b:.0f}"

        header = ["Eponym", *map(self.name, self.systems)]
        return table(header, [[e, *(cell(s, e) for s in self.systems)] for e in eponyms])

    def failures(self, per_system=10):
        """Take failures from every cause in turn, so one common cause cannot fill the list."""
        notes = {n["id"]: n for n in self.notes}
        out = ["# Failure examples\n"]
        out.append(
            f"Ten failures per system from the test and free-form notes at threshold {self.at}, "
            "grouped by cause and drawn from each cause in turn. The scored word is in **bold**.\n"
        )
        for s in self.systems:
            groups = defaultdict(list)
            for r in self.rows[s]:
                if r["split"] in ("test", "natural") and not r["control"]:
                    if score.failed(r, self.at):
                        groups[cause(r)].append(r)
            total = sum(map(len, groups.values()))
            chosen = defaultdict(list)
            queues = {c: spread(rows) for c, rows in sorted(groups.items())}
            while sum(map(len, chosen.values())) < min(per_system, total):
                for c, queue in queues.items():
                    if queue and sum(map(len, chosen.values())) < per_system:
                        chosen[c].append(queue.pop(0))
            out.append(f"\n## {self.name(s)}\n\n{total} failures in all.\n")
            for c, rows in chosen.items():
                out.append(f"\n**{c}** ({len(groups[c])} in all)\n")
                for r in rows:
                    text = notes[r["note"]]["text"]
                    label = f" (removed as {r['tag']})" if r["kind"] == score.OVER else ""
                    out.append(f"- `{r['note']}` {snippet(text, r['start'], r['end'])}{label}")
        return "\n".join(out) + "\n"

    def pooled(self):
        def cells(s):
            rows = [r for r in self.rows[s] if r["split"] != "natural"]
            return [self.with_ci(leaks(rows)), self.with_ci(overs(rows))]

        return self.per_system(["Leak", "Over-scrub"], cells)


def cause(row):
    """Group by what the system had to work with, since that is what it got wrong."""
    if row["kind"] == score.OVER:
        return {
            "disease": "Condition removed although the sentence says it is a disease",
            "ambiguous": "Condition removed where only the next sentence decides",
            "collision": "Condition removed in a note that also names the patient",
            "natural": "Condition removed in a free-form note",
        }[row["context"]]
    return {
        "name": "Name left visible despite a clear name cue",
        "ambiguous": "Name left visible where only the next sentence decides",
        "collision": "Name left visible in a note that also names the condition",
        "natural": "Name left visible in a free-form note",
    }[row["context"]]


def spread(rows):
    """Order rows so that different eponyms come first."""
    seen, first, rest = set(), [], []
    for r in rows:
        (rest if r["eponym"] in seen else first).append(r)
        seen.add(r["eponym"])
    return first + rest


def snippet(text, start, end, width=70):
    left, right = max(0, start - width), min(len(text), end + width)
    before = ("…" if left else "") + text[left:start]
    after = text[end:right] + ("…" if right < len(text) else "")
    return f"{before}**{text[start:end]}**{after}".replace("\n", " / ")


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.set_axisbelow(True)


def plot_rates(report, path):
    """Both error rates per system with intervals, on the test split and the free-form notes."""
    systems = report.systems[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.55 * len(systems) + 1.6), sharey=True)
    titles = {"test": "Held-out eponyms, generated notes", "natural": "50 free-form notes"}
    for ax, (split, title) in zip(axes, titles.items(), strict=True):
        for pick, color, label, offset in (
            (leaks, BLUE, "Leak: patient name left visible", 0.15),
            (overs, ORANGE, "Over-scrub: diagnosis removed", -0.15),
        ):
            for y, s in enumerate(systems):
                rows = pick(subset(report.rows[s], split=split))
                value = 100 * score.rate(rows, report.at)
                low, high = (100 * v for v in score.interval(rows, report.at, report.samples))
                ax.plot([low, high], [y + offset] * 2, color=color, lw=2, solid_capstyle="round")
                ax.plot(value, y + offset, "o", color=color, ms=8, mec="white", mew=1.5,
                        label=label if y == 0 else None)  # fmt: skip
                for rows in report.extra_runs[s].values():
                    value = 100 * score.rate(pick(subset(rows, split=split)), report.at)
                    ax.plot(value, y + offset * 2.2, "o", color="none", mec=color, ms=5, mew=1.2,
                            alpha=0.8)  # fmt: skip
        style(ax)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_xlim(-3, 103)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.set_xlabel("% of mentions (95% interval)", color=MUTED, fontsize=9)
    axes[0].set_yticks(range(len(systems)), [report.name(s) for s in systems], color=INK)
    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(plt.Line2D([], [], ls="", marker="o", mfc="none", mec=MUTED, ms=5, mew=1.2))
    labels.append("Other training runs")
    fig.legend(handles, labels, loc="upper left", ncol=3, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def plot_curves(report, path):
    """Leak against over-scrub as the threshold moves, one panel per system."""
    columns = 3
    count = -(-len(report.systems) // columns)
    fig, axes = plt.subplots(count, columns, figsize=(10, 3.2 * count), sharex=True, sharey=True)
    for ax in axes.flat[len(report.systems) :]:
        ax.set_visible(False)
    for ax, s in zip(axes.flat, report.systems, strict=False):
        for split, color, label in (
            ("test", INK, "Held-out eponyms, generated"),
            ("natural", AQUA, "Free-form notes"),
        ):
            rows = subset(report.rows[s], split=split, control=False)
            points = score.curve(rows)
            x, y = [100 * p[1] for p in points], [100 * p[2] for p in points]
            ax.plot(x, y, color=color, lw=2, drawstyle="steps-post", label=label)
            over, leak = (100 * score.rate(pick(rows), report.at) for pick in (overs, leaks))
            ax.plot(over, leak, "o", color=color, ms=8, mec="white", mew=1.5, clip_on=False)
        style(ax)
        ax.grid(color=GRID, lw=0.8)
        ax.set(xlim=(0, 100), ylim=(0, 100))
        ax.set_title(report.name(s), loc="left", fontsize=10, color=INK)
    for ax in axes[:, 0]:
        ax.set_ylabel("Leak %", color=MUTED, fontsize=9)
    for ax in axes.flat[max(0, len(report.systems) - columns) : len(report.systems)]:
        ax.set_xlabel("Over-scrub %", color=MUTED, fontsize=9)
        ax.tick_params(labelbottom=True)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", ncol=2, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.16 / count))
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def write_reports():
    report = Report()
    n = {s: sum(x["split"] == s for x in report.notes) for s in ("test", "natural")}
    mentions = {
        split: [
            len(pick(subset(next(iter(report.rows.values())), split=split)))
            for pick in (leaks, overs)
        ]
        for split in n
    }
    strata = ["common", "uncommon", "rare"]
    kinds = ["surname", "given", "word"]
    text = f"""# Results

Generated by `eponymbench score`. Do not edit.

- **Leak**: a person's surname, the same string as an eponym, is left visible.
- **Over-scrub**: the eponym in a condition is removed.
- Any label counts as a removal. Partial overlaps count against the system in both directions.
- Brackets are 95% bootstrap intervals that resample eponyms. The threshold is {report.at} unless
  stated. An interval of zero width means no eponym failed, not that the true rate is zero.

## Held-out eponyms

{n["test"]} generated notes about 18 eponyms that no fine-tuned system saw in training
({mentions["test"][0]} name mentions, {mentions["test"][1]} condition mentions).

{report.headline("test")}
Control leak is the same note with an ordinary surname of similar frequency in the US Census.
Collision penalty is the leak rate on eponym surnames minus the rate on those matched controls.
Pairs solved is the share of ambiguous pairs, identical up to the second sentence, where the person
is hidden **and** the condition is kept.

![Leak and over-scrub by system](rates.png)

## Free-form notes

{n["natural"]} notes written without the generator's sentence frames
({mentions["natural"][0]} name mentions, {mentions["natural"][1]} condition mentions).

{report.natural()}
The set is small. Zero failures in {mentions["natural"][0]} name mentions still allows a true rate
of up to {pct(1 - 0.025 ** (1 / mentions["natural"][0]))} (exact 95% bound, if mentions were
independent).

## Variation between training runs

The two fine-tuned systems again, trained with other seeds on the same data. Everywhere else in this
report they stand for one run, the one whose weights are published, so differences smaller than the
spread here mean little.

{report.training_runs()}
## Moving the threshold

![Leak against over-scrub](curves.png)

Each dot is the operating point at {report.at}. Presidio gives every spaCy entity the same score, so
it has one operating point and no real curve.

### Threshold policy

Pick the threshold on validation notes: the least over-scrubbing with a leak rate of at most
{pct(report.max_leak)}, and the lowest such threshold when several tie. Then apply it unchanged.
"None" means no threshold down to 0.001 met the limit.

{report.policy()}
## By context (held-out eponyms)

{report.by_context()}
## Familiar and held-out sentence frames (held-out eponyms)

{report.by_frame()}
### Each held-out frame

Leak / over-scrub. The text of each frame is in `src/eponymbench/templates.py`.

{report.by_held_out_frame()}
## By kind of surname

Fine-tuned systems are scored on held-out eponyms only, the others on all 60.

Leak by how common the surname is:

{report.by_surname("stratum", strata, leaks)}
Over-scrub by how common the surname is:

{report.by_surname("stratum", strata, overs)}
Leak by whether the surname is also a given name or an ordinary word:

{report.by_surname("also", kinds, leaks)}
Over-scrub by the same grouping:

{report.by_surname("also", kinds, overs)}
## Per eponym (held-out eponyms)

Leak % / over-scrub %.

{report.by_eponym()}
## All generated notes, pooled

All 60 eponyms, **including the notes the two fine-tuned systems were trained on**, so their rows
here do not measure generalization.

{report.pooled()}"""
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "results.md").write_text(text)
    (REPORTS / "failures.md").write_text(report.failures())
    summary = {
        s: {
            split: dict(
                leak=score.rate(leaks(rows), report.at),
                over_scrub=score.rate(overs(rows), report.at),
            )
            for split in ("test", "natural")
            if (rows := subset(report.rows[s], split=split))
        }
        for s in report.systems
    }
    (REPORTS / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    plot_rates(report, REPORTS / "rates.png")
    plot_curves(report, REPORTS / "curves.png")
    print(text.split("![Leak and over-scrub")[0])
    print(f"Full report: {REPORTS / 'results.md'}")

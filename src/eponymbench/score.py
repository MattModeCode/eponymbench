"""Span matching, leak and over-scrub rates, and cluster bootstrap intervals.

One matching rule, and it counts partial overlaps against the system both ways:
  - a NAME mention leaks if any of its characters stays visible;
  - a CLINICAL mention is over-scrubbed if any of its characters is removed.
So each mention reduces to one number, the highest threshold at which it is still redacted.
"""

import math

import numpy as np

LEAK, OVER = "leak", "over"


def redaction_score(mention, spans):
    """Score at which a gold mention counts as redacted. Each span is (start, end, label, score).

    Only letters and digits count: leaving the space inside a removed address reveals nothing.
    """
    covered = [
        max((s[3] for s in spans if s[0] <= i < s[1]), default=0.0)
        for i, character in enumerate(mention["text"], mention["start"])
        if character.isalnum()
    ]
    return max(covered) if mention["label"] == "CLINICAL" else min(covered)


def collect(notes, predictions):
    """One row per target mention. Incidental people are labelled but not scored."""
    rows = []
    for note in notes:
        spans = predictions[note["id"]]
        for m in note["spans"]:
            if not m["target"]:
                continue
            hit = [s for s in spans if s[0] < m["end"] and s[1] > m["start"]]
            rows.append(
                dict(
                    note=note["id"],
                    split=note["split"],
                    context=note["context"],
                    frame=note["template"],
                    held_out_frame=note["template_held_out"],
                    pair=note["pair"],
                    eponym=note["eponym"],
                    stratum=note["stratum"],
                    also=note["also"],
                    control=note["role"] == "control",
                    kind=LEAK if m["label"] == "NAME" else OVER,
                    score=redaction_score(m, hit),
                    tag=max(hit, key=lambda s: s[3])[2] if hit else None,
                    start=m["start"],
                    end=m["end"],
                )
            )
    return rows


def failed(row, threshold):
    """Leak: a person's name left visible. Over-scrub: a condition removed."""
    redacted = row["score"] >= threshold
    return not redacted if row["kind"] == LEAK else redacted


def rate(rows, threshold):
    return sum(failed(r, threshold) for r in rows) / len(rows) if rows else float("nan")


def _by_eponym(rows, threshold, eponyms):
    table = np.zeros((len(eponyms), 2))
    index = {e: i for i, e in enumerate(eponyms)}
    for r in rows:
        table[index[r["eponym"]]] += failed(r, threshold), 1
    return table


def interval(rows, threshold, samples, minus=None):
    """95% interval for a rate, or for a difference of rates when `minus` is given.

    Resamples eponyms, not mentions: notes about one eponym are not independent.
    """
    eponyms = sorted({r["eponym"] for r in rows})
    draws = np.random.default_rng(0).multinomial(
        len(eponyms), np.full(len(eponyms), 1 / len(eponyms)), size=samples
    )

    def resampled(group):
        fails, totals = (draws @ _by_eponym(group, threshold, eponyms)).T
        return fails / totals

    values = resampled(rows) - (resampled(minus) if minus else 0)
    return tuple(float(v) for v in np.percentile(values, [2.5, 97.5]))


def pairs_solved(rows, threshold):
    """Share of ambiguous pairs where the person is hidden and the condition is kept."""
    pairs = {}
    for r in rows:
        if r["context"] == "ambiguous" and not r["control"]:
            pairs.setdefault(r["pair"], []).append(not failed(r, threshold))
    return sum(all(v) for v in pairs.values()) / len(pairs)


def choose_threshold(rows, max_leak):
    """Least over-scrubbing among thresholds whose leak rate is within the limit.

    Ties go to the lowest threshold, which redacts more: a leak is the worse mistake.
    """
    names = [r for r in rows if r["kind"] == LEAK]
    conditions = [r for r in rows if r["kind"] == OVER]
    # between two scores nothing changes, so the lowest useful threshold sits just above a score
    candidates = {r["score"] for r in rows if r["score"] > 0}
    candidates |= {math.nextafter(r["score"], 2) for r in conditions}
    within = [t for t in candidates if rate(names, t) <= max_leak]
    if not within:
        return None
    return min(within, key=lambda t: (rate(conditions, t), t))


def curve(rows):
    """(threshold, over-scrub, leak) for every distinct operating point."""
    names = np.array([r["score"] for r in rows if r["kind"] == LEAK])
    conditions = np.array([r["score"] for r in rows if r["kind"] == OVER])
    thresholds = np.unique(np.concatenate([names, conditions, [1.01]]))
    return [
        (float(t), float((conditions >= t).mean()), float((names < t).mean()))
        for t in thresholds[thresholds > 0]
    ]

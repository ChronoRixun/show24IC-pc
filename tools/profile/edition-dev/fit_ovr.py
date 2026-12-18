"""Developer check: python fit_ovr.py <Show 24 1.00 folder> (requires NumPy).

Use the MLB and affiliated minor league rows. Exclude closers (no CP in r2)
and saturated OVR 99 when fitting. Split each position by row order modulo
five for held-out predictions, including the capped rows in evaluation.
The pack builder uses only the fixed aggregate coefficients in ovr.py.
"""
from collections import defaultdict
from pathlib import Path
import sys

import edition_paths  # Make the sibling runtime modules importable.
import ovr
import rosterpack as rp


def samples(game):
    roster = rp.Roster.load(game / "FRONTEND/STATS", "PLAYERS.BIN")
    raw = roster._players
    groups = defaultdict(list)
    for row in range(3335):
        packed = roster._prof + row*299 + 28
        team = rp._get(raw, packed, 0, 9)
        if not (team < 30 or 35 <= team < 125):
            continue
        pos = rp.POSITIONS[rp._get(raw, packed, 15, 6)]
        if pos == "P":
            pos = rp.ROLES[rp._get(raw, packed, 21, 3)]
            if pos == "CP":
                continue
        start = roster._att + row*37 + 3
        attrs = dict(zip(rp.ATTRIBUTES, raw[start:start+20]))
        at = roster._pit + row*31
        pitches = [{k: raw[at+off+i] for k, off in rp.PITCH_FIELDS.items()}
                   for i in range(6) if raw[at+i] != 255]
        arm = dict(zip(rp.PITCHING, raw[at+6:at+12]))
        values = ovr.features(pos, dict(attributes=attrs, pitching=arm, pitches=pitches))
        groups[pos].append(([1] + values, attrs["overall"]))
    return groups


def main(game):
    import numpy as np

    print("Position  rows  held-out R2   MAE    max   rounded within 2")
    for pos, rows in sorted(samples(game).items()):
        x, y = map(np.array, zip(*rows))
        fit = y < 99
        coefficients = np.linalg.lstsq(x[fit], y[fit], rcond=None)[0]
        weights = tuple(round(float(v)*ovr.SCALE) for v in coefficients)
        if weights != ovr.WEIGHTS[pos]:
            raise ValueError(f"coefficient mismatch for {pos}: {weights}")
        prediction = np.empty(len(y))
        for fold in range(5):
            test = np.arange(len(y)) % 5 == fold
            train = fit & ~test
            prediction[test] = x[test] @ np.linalg.lstsq(x[train], y[train], rcond=None)[0]
        prediction = prediction.clip(1, 99)
        err = abs(prediction-y)
        r2 = 1 - np.mean(err**2)/np.var(y)
        within = sum(abs(np.rint(prediction)-y) <= 2)
        print(f"{pos:>6} {len(y):>6} {r2:>12.5f} {err.mean():6.3f} {err.max():6.3f} {within:>8}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

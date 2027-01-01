"""Recompute the blind comparisons without the private source passages."""
import json
from collections import Counter
from pathlib import Path
from statistics import median

results = json.loads(Path(__file__).with_name("stats.json").read_text())
models = {
    "baseline": "Sol v0.10 / no skill",
    "A": "Sol A / v0.10",
    "B": "Sol B / v0.10",
    "C": "Sol C / v0.10",
    "B-Terra": "Terra B / v0.10",
    "B-vs-none": "Sol B / no skill",
    "C-vs-none": "Sol C / no skill",
}
assert results.keys() == models.keys()
for key in "ABC":
    assert all(abs(a - b) < 0.001 for a, b in zip(
        results[key]["old_distance"], results["baseline"]["new_distance"]
    ))
for key in "BC":
    assert results[key]["new_distance"] == results[key + "-vs-none"]["new_distance"]
expected = {f"R{i+1}" for i in range(8)} | {f"G{i+1}" for i in range(4)}
for model, label in models.items():
    row = results[model]
    scores = row["scores"]
    assert scores.keys() == expected
    for pair in scores.values():
        assert len(pair) == 2
        assert all(len(z) == 4 and set(z) <= set("+-=") for z in pair)
    distances = [row[k] for k in ("old_distance", "new_distance")]
    assert all(len(d) == 8 and min(d) >= 0 for d in distances)
    print(label, *(round(median(d), 1) for d in distances))
    for n, dim in enumerate(["overall", "fidelity", "naturalness", "voice"]):
        for subset in (["", "R", "G"] if n == 0 else [""]):
            tally = Counter(
                a[n] if a[n] == b[n] else "?"
                for k, (a, b) in scores.items() if k.startswith(subset)
            )
            print(dim, subset, *(tally[h] for h in "+-=?"))

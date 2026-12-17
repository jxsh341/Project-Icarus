"""ARC-WP01 Workstream A: profile the frozen benchmarks_v2 per-neuron records."""
import json
from pathlib import Path

names = ["circuit_propagation", "stimulus_response", "sugar_recruitment", "spontaneous"]
sets = {}
for name in names:
    p = Path(f"benchmarks_v2/{name}/trials.jsonl")
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    seeds = [r["seed"] for r in rows]
    neurons = set()
    for r in rows:
        neurons |= set(r.get("per_neuron_rates_hz", {}).keys())
    sets[name] = neurons
    print(f"{name}: trials={len(rows)} seeds={min(seeds)}-{max(seeds)} "
          f"distinct_neurons={len(neurons)} MN9L_10331_present={'10331' in neurons}")

a = sets["circuit_propagation"]; b = sets["stimulus_response"]
c = sets["sugar_recruitment"]; s = sets["spontaneous"]
print("overlap stim&prop:", len(a & b), "| sugar&stim:", len(c & b), "| sugar&prop:", len(c & a))
print("sugar-only neurons:", len(c - a - b), "| spontaneous neurons:", len(s))

md = Path("benchmarks_v2")
for p in sorted(md.rglob("*")):
    if p.is_file() and p.suffix != ".jsonl":
        print("other file:", p, p.stat().st_size)

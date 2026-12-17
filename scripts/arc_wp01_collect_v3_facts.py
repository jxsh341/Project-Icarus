"""Collect the P4b B-added footprint evidence (correction 2) + rep-level hashes."""
import hashlib
import json
from pathlib import Path

MAIN = Path("C:/Users/user/fly-cognition")
for r in range(4):
    f = MAIN / f"results/phase7p4b/rep_r{r}/footprints.json"
    fp = json.loads(f.read_text())
    print(f"p4b rep_r{r}:", "b_added_n", fp["b_added_n"],
          "b_added_sha", fp["b_added_sha256"][:20], "…",
          "overlap_a_b", fp["overlap_a_b"], "rank_a_n", fp["rank_a_n"],
          "rank_a_sha", fp["rank_a_sha256"][:12], "…",
          "combined_vs_pristine_n", fp["combined_vs_pristine_n"])
# also the P4 (non-b) footprints for reference
f0 = json.loads((MAIN / "results/phase7p4/rep_r0/footprints.json").read_text())
print("p4 rep_r0 keys:", sorted(f0.keys()))
# P4b erasure probe evidence: count probe rows in rep_r0 unl.jsonl
rows = [json.loads(l) for l in (MAIN / "results/phase7p4b/rep_r0/unl.jsonl").read_text().splitlines() if l.strip()]
probes = [r for r in rows if r.get("stage") == "probe"]
print("p4b rep_r0 unl probe rows:", len(probes), "(pattern: cycles", sorted({r["cycle"] for r in probes}), "x ptypes", sorted({r["ptype"] for r in probes}), "x 2 seeds)")
# P4B verdict digest of the harness
vd = json.loads((MAIN / "results/phase7p4b/P4B_VERDICT.json").read_text())
print("P4B_VERDICT keys:", sorted(vd.keys())[:12])

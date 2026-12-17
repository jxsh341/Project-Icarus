"""Post-execution verification of the WP01-C v4.1 run artifacts."""
import json
from pathlib import Path

out = Path("C:/Users/user/arc-wp01-worktree/results/arc_wp01/replay_exec")

# 1. incidents + attempt accounting in the master log
events = [json.loads(l) for l in (out / "exec_log.jsonl").read_text().splitlines() if l.strip()]
kinds = {}
for e in events:
    kinds[e["event"]] = kinds.get(e["event"], 0) + 1
print("exec_log event counts:", kinds)
bad = [e for e in events if str(e.get("event", "")).startswith(("E1", "E3", "E4", "E7"))]
print("incident events in log:", bad if bad else "NONE")

# 2. VERDICT.json
v = json.loads((out / "VERDICT.json").read_text())
print("\nceiling_used:", v["ceiling_used"])
print("axis_A:", json.dumps(v["axis_A"], indent=1))
print("axis_B:", json.dumps(v["axis_B"], indent=1))

# 3. per-rep: the descriptive edge-identity hashes vs the P4b family
print("\nper-rep detail:")
fam = {"d27905a1": "P4b 37-edge (r0/r1/r3)", "f86003df": "P4b 38-edge outlier (r2)"}
for s in ("calibration", "validation"):
    for rk in range(4):
        r = json.loads((out / f"{s}_r{rk}" / "rep_result.json").read_text())
        ep1 = r["episodes"][0]
        sha12 = ep1["modified_sha"][:12]
        fam_hit = [name for k, name in fam.items() if sha12.startswith(k)]
        er = r["erasure"]
        print(f"  {s}_r{rk}: episodes={len(r['episodes'])} aloneB={ep1['aloneB_hz']} "
              f"mod_n={ep1['modified_n']} sha={sha12}{'==' + fam_hit[0] if fam_hit else ' (NEW identity)'} "
              f"| outside_eligible(desc)={ep1.get('outside_eligible_descriptive', '?')} "
              f"| overlap_a1={0 if not r['incidents'] else r['incidents']} "
              f"| f_meas25={er['f_meas25']} aloneA25={er['aloneA25']} b_unch={er['b_unchanged']} "
              f"band_desc={er['band_check_descriptive']} A={r['axis_A_success']} B={er['axis_B_pass']}")

# 4. quarantine state
q = out / "quarantine"
print("\nquarantined attempts:", [p.name for p in q.iterdir()] if q.exists() else "none")

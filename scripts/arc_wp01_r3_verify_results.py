"""Post-execution verification of the Replay C/R3 run artifacts."""
import json
from pathlib import Path

out = Path("C:/Users/user/arc-wp01-worktree/results/arc_wp01/replay_r3_exec")

# 1. incidents in the master log
events = [json.loads(l) for l in (out / "exec_log.jsonl").read_text().splitlines() if l.strip()]
kinds = {}
for e in events:
    kinds[e["event"]] = kinds.get(e["event"], 0) + 1
print("exec_log event counts:", kinds)
bad = [e for e in events if str(e.get("event", "")).startswith(("E1", "E3", "E4", "E7"))]
print("incident events:", bad if bad else "NONE")

# 2. VERDICT
v = json.loads((out / "VERDICT.json").read_text())
print("\ncumulative_ledger:", v["cumulative_ledger"])
print("axis_A:", json.dumps(v["axis_A"], indent=1))
print("axis_B:", json.dumps(v["axis_B"], indent=1))

# 3. per-rep: structural gate + acquisition + erasure + edge identities
print("\nper-rep detail:")
fam = {"d27905a1": "37-edge P4b/WP01-C family", "f86003df": "38-edge family member"}
for s in ("calibration", "validation"):
    for rk in range(4):
        r = json.loads((out / f"{s}_r{rk}" / "rep_result.json").read_text())
        ep1 = r["episodes"][0]
        sha12 = ep1["modified_sha"][:12]
        fam_hit = [n for k, n in fam.items() if sha12.startswith(k)]
        rows = [json.loads(l) for l in (out / f"{s}_r{rk}" / "rep.jsonl").read_text().splitlines() if l.strip()]
        g = [x for x in rows if x.get("event") == "structural_gate"][0]
        er = r["erasure"]
        print(f"  {s}_r{rk}: episodes={len(r['episodes'])} aloneB={ep1['aloneB_hz']} "
              f"gate[cue_inc={g['cue_incident']} one_hop={g['one_hop_confined']} a1_disj={not g['overlap_a1']}] "
              f"mod_n={ep1['modified_n']} sha={sha12}{'==' + fam_hit[0] if fam_hit else ' NEW'} "
              f"| f_meas25={er['f_meas25']} aloneA25={er['aloneA25']} b_unch={er['b_unchanged']} "
              f"band_desc={er['band_check_descriptive']} A={r['axis_A_success']} B={er['axis_B_pass']}")

# 4. quarantine + isolation check
q = out / "quarantine"
print("\nquarantined attempts:", [p.name for p in q.iterdir()] if q.exists() else "none")
wp = Path("C:/Users/user/arc-wp01-worktree/results/arc_wp01/replay_exec")
print("WP01-C evidence root untouched (untested here - R3 wrote only to replay_r3_exec):",
      sorted(p.name for p in out.iterdir()))

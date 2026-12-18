"""Collect P4b per-rep erasure numbers + the exact criterion code."""
import json
from pathlib import Path

MAIN = Path("C:/Users/user/fly-cognition")

vd = json.loads((MAIN / "results/phase7p4b/P4B_VERDICT.json").read_text())
r0 = vd["reps"][0]
print("rep0 numbers:", json.dumps({k: r0[k] for k in
      ["aloneA25", "aloneA_acq", "aloneB25", "aloneB_acq", "cosA25", "cosB25",
       "f_meas25", "b_unchanged", "overlap", "c0_acquired_both", "c1", "c3", "c4", "guard_ok"]}, indent=1))

# find the analysis script computing c1/c3/c4
for cand in ["phase7p4b_analysis.py", "phase7p4_analysis.py"]:
    p = MAIN / "scripts" / cand
    if p.exists():
        src = p.read_text()
        if "c1" in src and "aloneA25" in src:
            print(f"== {cand} criteria code ==")
            lines = src.splitlines()
            for i, l in enumerate(lines):
                if "aloneA25" in l or ("c1 " in l and "=" in l) or "c3 " in l or "c4 " in l or "f_meas25" in l or "INNATE" in l or "innate" in l:
                    print(f"{i+1}: {l}")
            break

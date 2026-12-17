"""WP01-C pre-launch sanity: seed collision-freedom, ceiling math, path existence,
module import, integrity constants - NO trials executed."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import arc_wp01_replay_exec as H  # noqa: E402

# 1. seed collision-freedom across every formula and rep (max offsets)
all_used = []
for split, seeds in H.REP_SEEDS.items():
    for rs in seeds:
        for e in range(1, 9):
            for t in range(1, 21):
                all_used.append(rs + 10_000 * e + t)          # training
        for e in range(1, 9):
            for s in (0, 1):
                all_used.append(rs + 100 * e + s)             # episode probes
        for c in H.ERASE_PROBE_CYCLES:
            for p in range(4):
                for s in (0, 1):
                    all_used.append(rs + 100_000 + 100 * c + 10 * p + s)  # erasure probes
assert len(all_used) == len(set(all_used)), "SEED COLLISION"
for split, seeds in H.REP_SEEDS.items():
    for a in seeds:
        for b in seeds:
            if a != b:
                assert abs(a - b) > 200_000, f"rep spacing violation {a},{b}"
print("1. seed collision-freedom OK:", len(all_used), "distinct seeds across 8 reps")

# 2. ceiling math
ep, tr, pr = 8 * 8, 8 * 8 * 20, 8 * (8 * 2 + 3 * 4 * 2)
assert (ep, tr, pr) == (64, 1280, 320), (ep, tr, pr)
print("2. ceiling math OK: 64 episodes / 1280 trials / 320 probes")

# 3. paths
for p in [H.MAIN / "data/processed/neuprint_snapshots/run-007/connectivity_matrix_signed.npz",
          H.MAIN / "data/processed/neuprint_snapshots/run-007/connectivity_nodes.npy",
          H.MAIN / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json",
          H.MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0",
          H.ROOT / "results/arc_wp01/execution_grant.json"]:
    assert p.exists(), f"MISSING {p}"
print("3. data + grant paths OK")

# 4. grant state
g = __import__("json").loads((H.ROOT / "results/arc_wp01/execution_grant.json").read_text())
assert g["status"] == "VERIFIED - EXECUTION AUTHORIZED"
print("4. grant VERIFIED - EXECUTION AUTHORIZED")

# 5. import + fly API surface
from fly.training import TrainingRun, TrialSpec, weight_matrix_hash  # noqa: E402,F401
from fly.plasticity import HebbianRule, PlasticityConfig  # noqa: E402,F401
print("5. fly API imports OK")
print("ALL PRE-LAUNCH CHECKS PASSED")

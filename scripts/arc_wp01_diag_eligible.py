"""Diagnose matrix orientation: where do A1's recorded footprint edges sit
relative to A1's stimulated set (cue-A GRNs + sugar), row-wise vs column-wise?"""
import dataclasses
import sys
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fly.plasticity import HebbianRule, PlasticityConfig, PlasticityGuard, Semantics, StabilityThresholds  # noqa: E402
from fly.training import TrainingRun  # noqa: E402

MAIN = Path("C:/Users/user/fly-cognition")
MN9_L = 10331
base_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
pristine = sparse.load_npz(base_dir / "connectivity_matrix_signed.npz").tocsr()
nodes = np.load(base_dir / "connectivity_nodes.npy").tolist()
print("matrix shape:", pristine.shape, "nnz:", pristine.nnz, "dtype:", pristine.dtype)

r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
rule = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP, w_max=766.0))
g = PlasticityGuard(StabilityThresholds(max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
                                        inh_weight_drift_frac=0.20))
base_m = TrainingRun.load(r1ck, pristine, nodes, rule, g, MN9_L).matrix.copy()

d = (base_m - pristine).tocoo()
rank_a = sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)
import hashlib, json  # noqa: E402
print("rank_a n:", len(rank_a), "sha:", hashlib.sha256(json.dumps(rank_a).encode()).hexdigest()[:16])

cueA = [15957, 16327]
grn = json.loads((MAIN / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text(encoding="utf-8"))
sugar = [r["bodyId"] for r in grn["sugar_R"]]
stim = set(cueA) | set(sugar)

# row-wise 1-hop (i.e., cells c as PRE -> targets j = row c)
row_onehop = set()
col_onehop = set()
pc = pristine.tocoo()
rows_of = {}
cols_of = {}
for i, j, v in zip(pc.row, pc.col, pc.data):
    if v != 0:
        rows_of.setdefault(int(i), set()).add(int(j))
        cols_of.setdefault(int(j), set()).add(int(i))
for c in stim:
    row_onehop |= rows_of.get(c, set())
    col_onehop |= cols_of.get(c, set())

pre_row = set(stim) | row_onehop   # if (pre,post): modified i should be here
pre_col = set(stim) | col_onehop   # if (post,pre): modified j should be here
i_in_row = sum(1 for (i, j) in rank_a if i in pre_row)
j_in_row = sum(1 for (i, j) in rank_a if j in pre_row)
print(f"A1 footprint: i in row-wise eligible: {i_in_row}/25 ; j in col-wise eligible: {j_in_row}/25")
print("sample rank_a edges:", rank_a[:6])
print("row_onehop size:", len(row_onehop), "col_onehop size:", len(col_onehop))

"""D1 diagnostic - ANALYTICAL, NON-INVASIVE (no simulations, no reruns,
no substrate modification; B1 stays closed).

Question (reviewer-framed): why does a correctly captured, structurally
qualified edge set fail to produce a measurable response at the designated
readout (MN9_L = 10331)?

Method: pure graph and weight analysis on committed evidence and the frozen
substrate state (R1CK + run-007), plus ALGEBRAIC reconstruction of the
capture update (dw = eta_c * c_max * tag = 4.0 * 20.0 * 1.0 = +80.0 per
tagged edge, V_CLIP composed) - the capture rule is deterministic, so the
post-capture weight values are recoverable by arithmetic, not simulation.
simulate_lif is NEVER called.

Steps:
  1. reachability: is MN9_L reachable from CUE_B (14094) at all? at what
     hop distance?  contrast with CUE_A (15957, the working A1 pathway).
  2. where the captured edges land relative to the readout: direct hits
     (j == 10331), 1-hop hits (j -> 10331), 2/3-hop paths.
  3. effective input comparison: for the readout's in-neighbourhood,
     compute the effective weight support reachable from A (existing,
     functional) vs from B post-capture (the +80 updates).
  4. LIF anchor: from the recorded probe evidence, cue A drives the readout
     to 65-82 Hz - the A-side input scale is what "above threshold" looks
     like; the B-side contribution is compared against it.
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
import scipy.sparse as sparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

MAIN = ROOT.parent / "fly-cognition"
if not MAIN.exists():
    MAIN = ROOT  # fallback: single-repo layout
RUN007 = MAIN / "data/processed/neuprint_snapshots/run-007"
R1CK = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"

MN9_L = 10331
CUE_A = 15957
CUE_B = 14094
CAPTURE_DW = 80.0  # eta_c * c_max * tag = 4.0 * 20.0 * 1.0

out = {"question": "why captured, structurally-qualified edges give 0 Hz at MN9_L"}

# ---------- load substrate states (read-only) ----------
pristine = sparse.load_npz(RUN007 / "connectivity_matrix_signed.npz").tocsr()
node_ids = np.load(RUN007 / "connectivity_nodes.npy").tolist()
idx_of = {n: i for i, n in enumerate(node_ids)}

from fly.training import TrainingRun  # noqa: E402
from fly.dynamics.lif import LIFParams  # noqa: E402
from fly.plasticity import (HebbianRule, PlasticityConfig, Semantics,  # noqa: E402
                            PlasticityGuard, StabilityThresholds)
import dataclasses  # noqa: E402
rule0 = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                     w_max=766.0))
base_m = TrainingRun.load(R1CK, pristine, node_ids, rule0,
                          PlasticityGuard(StabilityThresholds(
                              max_spikes_per_trial=150_000,
                              spontaneous_rate_hz=5.0,
                              inh_weight_drift_frac=0.20)),
                          MN9_L).matrix  # read-only use
out["substrate"] = {"n": int(base_m.shape[0]),
                    "base_state": "R1CK ckpt_l1_gng521_feed_0 (A1-trained)"}

ai, bi = idx_of[CUE_A], idx_of[CUE_B]
ri = idx_of[MN9_L]

# ---------- 1. reachability ----------
def bfs_dist(m: sparse.csr_matrix, src: int, limit: int = 12) -> dict[int, int]:
    """hop distances from src over the BINARY structure of m (CSR: m[i,k]>0
    means edge i->k)."""
    ind = [m.indices[m.indptr[i]:m.indptr[i + 1]] for i in range(m.shape[0])]
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        if dist[u] >= limit:
            continue
        for v in ind[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist

dA = bfs_dist(base_m, ai)
dB = bfs_dist(base_m, bi)
out["reachability"] = {
    "CUE_A->MN9_L": dA.get(ri, "UNREACHABLE within 12 hops"),
    "CUE_B->MN9_L": dB.get(ri, "UNREACHABLE within 12 hops"),
    "CUE_A out-degree": int(base_m[ai].nnz),
    "CUE_B out-degree": int(base_m[bi].nnz),
    "CUE_A reachable within 12 hops": len(dA),
    "CUE_B reachable within 12 hops": len(dB),
}

# ---------- 2. captured edges vs readout ----------
reps = {}
for rep_dir in sorted((ROOT / "results/arc_wp01/tag_capture_b1_exec").iterdir()):
    f = rep_dir / "rep_result.json"
    if f.exists():
        reps[rep_dir.name] = json.loads(f.read_text())

cap_union, tagset_sizes = set(), []
for name, rep in reps.items():
    edges = {tuple(e) for e in rep["phases"]["stage_E2"]["footprint"]}
    tagset_sizes.append(len(edges))
    cap_union |= edges
out["captured_edges"] = {
    "tagset_sizes_per_rep": tagset_sizes,
    "union_n": len(cap_union),
    "all_cue_B_incident": all(p == bi for (p, q) in cap_union),
}
# node-id view of captured postsyn targets
cap_posts = sorted({q for (_, q) in cap_union})
cap_posts_ids = sorted(node_ids[q] for q in cap_posts)
out["captured_edges"]["postsyn_id_sample"] = cap_posts_ids[:12]

# direct / 1-hop / 2/3-hop relationship to MN9_L (structure, pre-capture)
mn_in = set(base_m.indices[base_m.indptr[ri]:base_m.indptr[ri + 1]])
out["readout_in_degree"] = len(mn_in)
cap_posts_idx = {q for (_, q) in cap_union}
d_from_caps = {}
for q in cap_posts_idx:
    d = bfs_dist(base_m, q, limit=6).get(ri)
    if d is not None:
        d_from_caps[q] = d
out["captured_to_readout"] = {
    "direct_hits (j == MN9_L)": int(ri in cap_posts_idx),
    "one_hop (j -> MN9_L directly)": len(cap_posts_idx & mn_in),
    "two_or_three_hops": sum(1 for d in d_from_caps.values() if 2 <= d <= 3),
    "any_path_within_6_hops": len(d_from_caps),
    "n_captured_postsyn": len(cap_posts_idx),
}
# contrast: A1 footprint (rank_a) position relative to readout
def edges_of(m, ref):
    """edges where m differs from ref (the harness's own definition)."""
    d = (m != ref).tocoo()
    return {(int(r), int(c)) for r, c in zip(d.row, d.col)}

rank_a = edges_of(base_m, pristine)
rank_posts = {q for (_, q) in rank_a}
d_from_rank = {q: bfs_dist(base_m, q, limit=6).get(ri)
               for q in rank_posts}
out["a1_footprint_to_readout"] = {
    "n_edges": len(rank_a),
    "postsyn_within_1_hop_of_MN9": len(rank_posts & mn_in),
    "any_path_within_6_hops": sum(1 for d in d_from_rank.values() if d is not None),
    "postsyn_ids": sorted(node_ids[q] for q in rank_posts),
    "direct_hits": int(ri in rank_posts),
}

# ---------- 3. effective weight support ----------
# post-capture B-side matrix by ALGEBRA on the arm-0 branch: w' = clip(w+80)
# with V_CLIP composition; captured edges all had tag=1.0 and signal=c_max.
cap_m = base_m.tolil(copy=True)
applied = 0
for (p, q) in cap_union:
    v = float(base_m[p, q])
    nv = v + CAPTURE_DW
    if v == 0.0:      # V_CLIP: zeroed edges stay dead
        continue
    if (v > 0) != (nv > 0):   # zero-crossing clamps to 0
        nv = 0.0
    cap_m[p, q] = max(min(nv, 766.0), -766.0)
    applied += 1
cap_m = cap_m.tocsr()
out["capture_update"] = {"edges_updated_algebraically": applied,
                          "dw_per_edge": CAPTURE_DW,
                          "note": "V_CLIP composition; zeroed edges stay dead"}

def support_into_readout(m, sources: set[int], max_depth: int = 3):
    """effective weight support reaching MN9_L from a source set: expand
    weighted paths up to max_depth edges; accumulate path gain whenever a
    path terminates directly on the readout."""
    # in-neighbour weights of the readout (not strictly needed once we walk
    # forward, but kept for the direct-hit summary)
    w_in = {}
    col = m[:, ri]
    for r in col.nonzero()[0]:
        w_in[int(r)] = float(col[r, 0])
    total, per_path = 0.0, []
    frontier = {s: (1.0, [s]) for s in sources}
    for depth in range(max_depth):
        nxt = {}
        for u, (gain, path) in frontier.items():
            if u == ri:
                continue  # do not expand through the readout itself
            row = m.getrow(u)
            for v, w in zip(row.indices, row.data):
                g = gain * float(w)
                if v == ri:
                    per_path.append((g, path + [v]))
                    total += g
                elif depth + 1 < max_depth and v not in path:
                    nxt[v] = (g, path + [v])
        frontier = nxt
    return total, per_path

supA_before, pathsA = support_into_readout(base_m, {ai})
supB_before, _ = support_into_readout(base_m, {bi})
supB_after, pathsB = support_into_readout(cap_m, {bi})
out["effective_support_into_MN9"] = {
    "cue_A (existing A1 pathway, functional 65-82 Hz)":
        supA_before,
    "cue_B pre-capture": supB_before,
    "cue_B post-capture (algebraic +80 on captured edges)": supB_after,
    "readout paths from cue_A (top 3 by gain)":
        [(round(g, 4), [node_ids[x] for x in p]) for g, p in
         sorted(pathsA, key=lambda t: -t[0])[:3]],
    "readout paths from cue_B post-capture (top 3 by gain)":
        [(round(g, 4), [node_ids[x] for x in p]) for g, p in
         sorted(pathsB, key=lambda t: -t[0])[:3]],
}

# ---------- 4. recorded probe anchors (no new simulations) ----------
probe_evidence = {}
for name, rep in reps.items():
    hz = [p["mn9_hz"] for p in rep["phases"]["stage_E1"]["probes"]
          if p["ptype"] == "cosA"]
    probe_evidence[name] = {"cosA_hz": hz[:2]}
out["probe_anchors"] = {
    "cue_A probes (working pathway)": probe_evidence["calibration_r0"]["cosA_hz"],
    "cue_B post-capture": 0.0,
    "note": "existing recorded evidence only; no simulation run here"}

dest = ROOT / "results/arc_wp01/d1_diagnostic.json"
dest.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(json.dumps(out, indent=1, default=str)[:6000])
print("saved:", dest)

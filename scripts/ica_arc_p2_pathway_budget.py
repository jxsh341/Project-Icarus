"""ICARUS-ARC P2 pathway-weight-budget analysis (STRICTLY COMPUTATIONAL).

Frozen artifacts only - no simulation, no new measurements, no experiments.
Question: are the measured cue-to-readout routes capable of delivering enough
effective activity to the FANC readouts, given topology, path weights, and the
measured post-acquisition state? Compares pre- vs post-acquisition cue->1-hop
budgets, enumerates 2-hop routes, computes 1-hop->readout budgets, and
calibrates against run-007's MN9_L (the only expression that ever worked).
Output: ranked mechanistic hypotheses, not a proven cause.
"""
import json

import numpy as np

from fly.api import FlySubstrate
from fly.fanc import FancSubstrate, ARC03
from fly.embodiment.body_graph import MN9_L, CUE_GRNS

K = 2.8853900817779268
FANC_READOUTS = [648518346459825924, 648518346459956996]
OUT = ARC03 / "p2_pathway_budget"


def col_in_edges(mat, col_body, node_ids):
    """All edges (j -> col_body): source body ids + weights, via CSR arrays."""
    target = int(np.where(node_ids == col_body)[0][0])
    rows = np.repeat(np.arange(mat.indptr.shape[0] - 1), np.diff(mat.indptr))
    mask = mat.indices == target
    src = rows[mask]
    w = mat.data[mask]
    keep = w > 0
    return {int(node_ids[s]): float(x) for s, x in zip(src[keep], w[keep])}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # ---- frozen FANC ----
    s7 = FlySubstrate.from_snapshot(); s7.initialize(); s7.resume()
    med7 = float(np.median(s7.matrix.data[s7.matrix.data > 0]))
    f = FancSubstrate.load(run007_median_nonzero_weight=med7)
    m = f.matrix
    ids = np.asarray(f.node_ids)
    nom = json.loads((ARC03 / "functional/nomination.json").read_text())
    gusp1 = next(c for c in nom["cue_candidates"] if c["name"] == "GUSP1")
    members = sorted(gusp1["members"])[:20]
    member_rows = [int(np.where(ids == x)[0][0]) for x in members]

    # 1-hop target set T (union of direct successors of members)
    t_edges = {}  # (i, j) -> w_pre
    for r in member_rows:
        row = m.getrow(r)
        for c, w in zip(row.indices.tolist(), row.data.tolist()):
            t_edges[(int(ids[r]), int(ids[c]))] = float(w)
    T = sorted({j for (_, j) in t_edges})

    # P1 engagement (calibration run 0) + per-run engaged target sets
    p1 = {k: json.loads((ARC03 / "p1_engagement" / f"calibration_run{k}.json").read_text())
          for k in range(4)}
    # Per-member multiset assignment: engaged_edges list is in eligible-edge order but
    # source-stripped; assign each engaged edge to its member by matching w_pre within
    # that member's eligible w_pre multiset (each w_pre usable once per member).
    member_pre = {mm: sorted(round(w, 6) for (i, j), w in t_edges.items() if i == mm)
                  for mm in members}
    eng_targets = {k: {} for k in p1}  # k -> {(i,j): dw}
    amb = {k: 0 for k in p1}
    for k, rec in p1.items():
        pool = {mm: list(member_pre[mm]) for mm in members}
        for e in rec["engaged_edges"]:
            pre6 = round(e["pre"], 6)
            owners = [mm for mm in members if pre6 in pool[mm]]
            if len(owners) >= 1:
                mm = owners[0]
                pool[mm].remove(pre6)
                if len(owners) > 1:
                    amb[k] += 1
                # find the (i,j) with this w_pre for member mm (pick any unassigned)
                for (i, j), w in t_edges.items():
                    if i == mm and abs(round(w, 6) - pre6) < 1e-9 and (i, j) not in eng_targets[k]:
                        eng_targets[k][(i, j)] = e["dw"]
                        break
    post_dw = eng_targets[0]  # calibration run 0
    eng_target_sets = {k: {j for (_, j) in d} for k, d in eng_targets.items()}

    res = {"K": K, "n_1hop_targets": len(T), "n_cue_1hop_edges": len(t_edges),
           "members": members,
           "p1_engaged_per_cal_run": {k: len(rec["engaged_edges"]) for k, rec in p1.items()},
           "readouts": {}, "run007_reference": {}}

    for R in FANC_READOUTS:
        inR = col_in_edges(m, R, ids)
        overlap = sorted(set(T) & set(inR))
        ov_w = [inR[j] for j in overlap]
        routes2 = [(i, j, t_edges[(i, j)], inR[j]) for (i, j) in t_edges if j in inR]
        # pre vs post budget into engaged 2-hop intermediates
        post_boost = []
        for (i, j, wpre_ij, w_jR) in routes2:
            dw = post_dw.get((i, j))
            post_boost.append({"i": i, "j": j, "w_pre_ij": wpre_ij,
                               "dw_ij": dw, "w_jR": w_jR})
        res["readouts"][str(R)] = {
            "in_degree": len(inR), "in_weight_sum": float(sum(inR.values())),
            "in_weight_max": float(max(inR.values())) if inR else 0.0,
            "overlap_with_1hop": len(overlap),
            "overlap_weights_sum": float(sum(ov_w)),
            "overlap_weights_max": float(max(ov_w)) if ov_w else 0.0,
            "cue_path_share_of_in_budget": float(sum(ov_w) / sum(inR.values())) if inR else 0.0,
            "overlap_targets_engaged_any_cal_run": sorted(
                {j for k in eng_target_sets for j in [x for x in eng_target_sets[k] if x in set(overlap)]}),
            "n_2hop_routes": len(routes2),
            "routes": sorted(post_boost, key=lambda x: -x["w_jR"])[:40],
        }

    # ---- run-007 reference (the expression that worked) ----
    m7 = s7.matrix; ids7 = np.asarray(s7.node_ids)
    t7 = set()
    for g in CUE_GRNS:
        r = int(np.where(ids7 == g)[0][0])
        row = m7.getrow(r)
        t7 |= {int(ids7[c]) for c in row.indices.tolist() if m7.data[list(row.indices).index(c)] > 0}
    inMN9 = col_in_edges(m7, MN9_L, ids7)
    ov7 = sorted(t7 & set(inMN9))
    res["run007_reference"] = {
        "cue_grns": CUE_GRNS, "MN9_L": MN9_L, "n_1hop_targets": len(t7),
        "MN9L_in_degree": len(inMN9), "MN9L_in_weight_sum": float(sum(inMN9.values())),
        "overlap_with_1hop": len(ov7),
        "overlap_weights": {str(j): inMN9[j] for j in ov7},
        "overlap_weights_sum": float(sum(inMN9[j] for j in ov7)),
        "overlap_weights_max": float(max(inMN9[j] for j in ov7)) if ov7 else 0.0,
    }
    (OUT / "pathway_budgets.json").write_text(json.dumps(res, indent=1))
    # console summary
    print(f"FANC 1-hop targets: {len(T)}, cue->1hop edges: {len(t_edges)}")
    for R, d in res["readouts"].items():
        print(f"\nREADOUT {R}: in_deg={d['in_degree']} in_sum={d['in_weight_sum']:.1f} "
              f"max_in={d['in_weight_max']:.2f}")
        print(f"  1-hop overlap: {d['overlap_with_1hop']} targets, weight_sum={d['overlap_weights_sum']:.3f} "
              f"max={d['overlap_weights_max']:.4f}, 2-hop routes={d['n_2hop_routes']}")
        for rt in d["routes"][:6]:
            dws = f"{rt['dw_ij']:.2f}" if rt["dw_ij"] is not None else "not-engaged(run0)"
            print(f"    i={rt['i']} j={rt['j']} w_ij_pre={rt['w_pre_ij']:.2f} dw={dws} w_jR={rt['w_jR']:.4f}")
        print(f"  route intermediates engaged in any cal run: {d['overlap_targets_engaged_any_cal_run']}")
    r7 = res["run007_reference"]
    print(f"\nRUN-007 REF: 1hop={r7['n_1hop_targets']} MN9L in_deg={r7['MN9L_in_degree']} "
          f"in_sum={r7['MN9L_in_weight_sum']:.1f} overlap={r7['overlap_with_1hop']} "
          f"ov_sum={r7['overlap_weights_sum']:.2f} ov_max={r7['overlap_weights_max']:.3f}")
    print("  overlap weights:", {k: round(v, 3) for k, v in list(r7["overlap_weights"].items())[:10]})


if __name__ == "__main__":
    main()

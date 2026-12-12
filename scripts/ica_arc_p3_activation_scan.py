"""ICARUS-ARC P3 activation-requirement scan v2 (frozen-code calibration ONLY).

Fixes v1: (1) activation = TARGET spikes only (v1 counted the Poisson-driven
presynaptic neuron's own spikes - params.r_poisson_Hz is frozen at 150 Hz, so
channel 1 is rate-fixed); (2) variable-rate drive uses the stim2 channel
(r_poisson2_Hz is a genuine argument); (3) dense-regime mean-conductance
threshold g_bar_act extracted from rows with inter-kick interval <= tau_syn.
Determines the readout's drive-to-activation requirement by direct deterministic
computation on the frozen simulate_lif (r3 prereg S4), BEFORE any telemetry
observation. No substrate, no experimental seeds, no graph access.
"""
import json

from scipy import sparse

from fly.dynamics.lif import LIFParams, simulate_lif

SCAN_SEEDS = [9001, 9002, 9003, 9004, 9005]   # frozen
W_GRID = [1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128, 162, 200]
R_GRID = [5, 10, 20, 50, 100, 150, 200, 300, 454]   # Hz; 454 = refractory ceiling
DENSE_R_MIN = 200                                  # inter-kick <= tau_syn (5 ms)
DURATION_MS = 1000.0


def target_spikes(w, r, seed):
    """Presynaptic neuron clamped to Poisson(r) via stim2 channel (variable rate),
    synaptic weight w to the target. Returns TARGET spike count only."""
    conn = sparse.csr_matrix(([float(w)], ([0], [1])), shape=(2, 2))
    run = simulate_lif(conn, [0, 1], LIFParams(), DURATION_MS,
                       stimulated2=[0], r_poisson2_Hz=float(r), seed=seed)
    return len(run.spike_times.get(1, []))


def main():
    table = []
    for w in W_GRID:
        for r in R_GRID:
            counts = [target_spikes(w, r, s) for s in SCAN_SEEDS]
            table.append({"w": w, "r": r, "D_wr": w * r,
                          "g_bar_mV": w * 0.275 * r * 0.005,
                          "target_counts": counts,
                          "activates_all5": all(c >= 1 for c in counts)})
    activating = [t for t in table if t["activates_all5"]]
    dense_act = [t for t in activating if t["r"] >= DENSE_R_MIN]
    sparse_act = [t for t in activating if t["r"] < DENSE_R_MIN]
    g_bar_act = min(t["g_bar_mV"] for t in dense_act) if dense_act else None
    lambda_act = g_bar_act / (0.275 * 0.005) if g_bar_act else None
    d_act_dense = min(t["D_wr"] for t in dense_act) if dense_act else None
    annex = {
        "purpose": "P3 frozen activation-requirement determination (r3 S4) - recorded BEFORE any telemetry observation",
        "v1_correction": "v1 counted the driver's own spikes and used the params-frozen 150 Hz channel-1; v2 counts TARGET spikes only and drives via the variable-rate stim2 channel",
        "frozen_constants": {"w_syn_mV": 0.275, "v0": -52.0, "v_thresh": -45.0, "u_th_mV": 7.0,
                              "tau_mbr_ms": 20.0, "tau_syn_ms": 5.0, "t_delay_ms": 1.8,
                              "t_refractory_ms": 2.2, "dt_ms": 0.1, "r_poisson_ch1_Hz": 150.0},
        "scan_grid": {"w_grid": W_GRID, "r_grid_Hz": R_GRID, "duration_ms": DURATION_MS,
                       "seeds": SCAN_SEEDS, "dense_regime_r_min": DENSE_R_MIN},
        "decision_rule": {"would_activate": "g_bar_R = sum_j w_jR(j)*w_syn*r_j*tau_s >= g_bar_act (dense-superposition criterion; multi-j superposition exact in mean-conductance)",
                           "single_kick_mode": "isolated-kick activation requires w > single-kick threshold (checked empirically by the scan rows at r < 200); recorded, not used for measured routes",
                           "E5": "would_activate(composition) while actual readout silent in an admissible calibration run"},
        "g_bar_act_mV": g_bar_act,
        "lambda_act_weight_hz": lambda_act,
        "d_act_dense_min_wr": d_act_dense,
        "dense_activating_rows": [{"w": t["w"], "r": t["r"], "D": t["D_wr"], "g_bar": t["g_bar_mV"]}
                                   for t in dense_act],
        "sparse_activating_rows": [{"w": t["w"], "r": t["r"], "D": t["D_wr"]}
                                    for t in sparse_act],
        "measured_route_context": {"J_weights": [10.57, 2.0, 2.0],
                                    "max_possible_g_bar_mV": 14.57 * 0.275 * 454 * 0.005},
        "table": table,
    }
    from fly.fanc import ARC03
    out = ARC03 / "p3_engagement"
    out.mkdir(parents=True, exist_ok=True)
    (out / "activation_requirement_scan.json").write_text(json.dumps(annex, indent=1))
    print(f"g_bar_act = {g_bar_act} mV | Lambda_act = {lambda_act} weight*Hz | d_act(dense) = {d_act_dense}")
    print("dense activating (w, r):", [(t["w"], t["r"]) for t in dense_act])
    print("sparse activating (w, r):", [(t["w"], t["r"]) for t in sparse_act])
    print("max possible g_bar on measured routes (all 3 at 454 Hz):",
          f"{14.57 * 0.275 * 0.454 * 5:.3f} mV")
    print("w=12-row behaviour (r: target_counts):",
          {t["r"]: t["target_counts"] for t in table if t["w"] == 12})


if __name__ == "__main__":
    main()

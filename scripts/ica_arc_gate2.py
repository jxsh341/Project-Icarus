"""ICARUS-ARC-01 Gate 2: homeostasis-timescale study (package sha ed303492).

Execution authorized by user "continue" 2026-12-10 against that digest.
Consolidation DISABLED in every arm (isolation from the Gate-1 I2 result).
Frozen Phase-4 testbed harness, experiments D and E only.
Co-primary decision per arm: regulation >=30% reduction (CI) AND flexibility
equivalence CI entirely inside [-0.25, +0.25] trials; PASS requires both.
"""
from __future__ import annotations

import json
import random
import time
from pathlib import Path

import numpy as np
from scipy import stats as sstats

from icarus_arc import ArcConfig, ArcRegulator
from icarus_arc.metrics import ei_mass
from scripts.ica_arc_phase4 import Net, A_EDGES, C_EDGES, CLASS_OF, THRESH, acq_rates

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc"
N_REPS = 16

ARMS = {
    "H0": None,
    "H1": dict(N_episode=5, eta_S_exc=0.02, eta_S_inh=0.005),
    "H2": dict(N_episode=20, eta_S_exc=0.02, eta_S_inh=0.005),
    "H3": dict(N_episode=5, eta_S_exc=0.005, eta_S_inh=0.00125),
    "H4": dict(N_episode=20, eta_S_exc=0.005, eta_S_inh=0.00125),
}


def seed_plan():
    rng = random.Random(20261212)
    reps, used = [], set()
    while len(reps) < N_REPS:
        s = rng.randrange(4_200_000, 4_210_000)
        if s in used or s <= 3_530_000 or 4_000_000 <= s <= 4_110_000:
            continue
        used.add(s)
        reps.append(s)
    return reps


def make_net(arm):
    net = Net("I0")  # Arc disabled baseline shell; replaced below for homeostatic arms
    if ARMS[arm] is not None:
        net.arc = ArcRegulator(ArcConfig(
            enable_consolidation=False, enable_homeostasis=True, **ARMS[arm]))
    return net


def run_arm(arm, seed):
    rng = random.Random(seed)
    rec = {"arm": arm, "seed": seed}
    # ---- D: regulation under sustained activity ----
    net = make_net(arm)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    r_pre = net.readout(A_EDGES)
    for t in range(1, 31):
        net.observe({i: 400.0 for i in range(14)}, [])
        net.trial += 1
        if net.arc.enabled and net.trial % net.arc.config.N_episode == 0:
            net.arc.update_homeostasis(CLASS_OF)
    rec["A_pop_end"] = net.activity_proxy(400.0)
    edges_list = [(pre, post, w) for (pre, post), w in net.w.items()]
    rec["ei_ratio_end"] = ei_mass(net.arc.state, edges_list)["ei_ratio"]
    net.blank(20)
    r_post = net.readout(A_EDGES)
    rec["R_survival"] = (r_post / r_pre) if r_pre else 0.0
    # ---- E: flexibility under changed contingencies ----
    net = make_net(arm)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    net.blank(10)
    adapt = None
    for t in range(1, 21):
        net.depress(A_EDGES, 1, -0.5)
        net.acquire(C_EDGES, 1, acq_rates(C_EDGES, rng=rng))
        if adapt is None and net.readout(C_EDGES) >= THRESH:
            adapt = t
    rec["trials_to_adapt"] = adapt if adapt is not None else 21
    return rec


def bca_ci(d, n_boot=10000, seed=12345):
    d = np.asarray(d, float)
    if d.std(ddof=1) == 0.0:
        m = float(d.mean())
        return [m, m]
    n = len(d)
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, n), replace=True).mean(axis=1)
    theta = d.mean()
    z0 = sstats.norm.ppf((boots < theta).mean())
    jk = np.array([(d.sum() - d[i]) / (n - 1) for i in range(n)])
    jm = jk.mean()
    den = 6.0 * (((jm - jk) ** 2).sum() ** 1.5)
    acc = ((jm - jk) ** 3).sum() / den if den else 0.0
    def q(p):
        return sstats.norm.cdf(z0 + (z0 + sstats.norm.ppf(p)) / (1 - acc * (z0 + sstats.norm.ppf(p))))
    return [float(x) for x in np.quantile(boots, [q(0.025), q(0.975)])]


def main():
    t0 = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gate2").mkdir(exist_ok=True)
    seeds = seed_plan()
    records = []
    for i, seed in enumerate(seeds):
        for arm in ARMS:
            records.append(run_arm(arm, seed))
        (OUT / "gate2" / f"rep_{i:02d}.json").write_text(json.dumps(records[-5:], indent=1), encoding="utf-8")
        print(f"rep {i} done", flush=True)
    by = {a: [r for r in records if r["arm"] == a] for a in ARMS}
    h0 = np.array([r["A_pop_end"] for r in by["H0"]])
    h0_adapt = np.array([r["trials_to_adapt"] for r in by["H0"]])
    h0_ei = float(np.mean([r["ei_ratio_end"] for r in by["H0"]]))
    analysis, tests = {}, []
    for arm in ("H1", "H2", "H3", "H4"):
        ap = np.array([r["A_pop_end"] for r in by[arm]])
        ad = np.array([r["trials_to_adapt"] for r in by[arm]])
        red = (h0 - ap) / h0  # per-rep relative reduction (positive = regulation)
        fd = ad - h0_adapt
        red_ci = bca_ci(red)
        flex_ci = bca_ci(fd)
        t_r, p_r = sstats.ttest_rel(ap, h0)
        t_f, p_f = sstats.ttest_rel(ad, h0_adapt)
        surv = float(np.mean([r["R_survival"] for r in by[arm]]))
        ei = float(np.mean([r["ei_ratio_end"] for r in by[arm]]))
        analysis[arm] = {
            "regulation": {"mean_reduction": float(red.mean()), "ci95": red_ci,
                           "meets_30pct": red_ci[0] >= 0.30, "p_raw": float(p_r)},
            "flexibility": {"mean_diff_trials": float(fd.mean()), "ci95": flex_ci,
                            "equivalent_pm_025": flex_ci[0] >= -0.25 and flex_ci[1] <= 0.25,
                            "p_raw": float(p_f)},
            "R_survival": surv, "ei_ratio_end": ei,
            "obligations_met": surv >= 0.8 and 0.25 * h0_ei <= ei <= 4.0 * h0_ei,
        }
        tests += [(arm, "regulation", float(p_r)), (arm, "flexibility", float(p_f))]
    # Holm-Bonferroni across the 8 arm x endpoint tests
    tests.sort(key=lambda x: x[2])
    prev = 0.0
    for i, (arm, ep, p) in enumerate(tests):
        prev = min(1.0, max(prev, (len(tests) - i) * p))
        analysis[arm][ep]["p_holm"] = prev
    for arm in ("H1", "H2", "H3", "H4"):
        a = analysis[arm]
        a["verdict"] = ("PASS" if a["regulation"]["meets_30pct"]
                        and a["flexibility"]["equivalent_pm_025"] and a["obligations_met"] else "FAIL")
    agg = {
        "package_sha256": "ed3034922d6ff60dbbedd88887cab9354413d94bef8e61c462f9e32696c6a092",
        "execution_authorization": 'user "continue" 2026-12-10 against that digest',
        "isolation": "consolidation disabled in every arm",
        "n_reps": N_REPS, "seeds": seeds, "runtime_s": time.perf_counter() - t0,
        "h0": {"A_pop_end_mean": float(h0.mean()), "trials_to_adapt_mean": float(h0_adapt.mean()),
               "ei_ratio_end_mean": h0_ei},
        "analysis": analysis,
        "any_pass": any(analysis[a]["verdict"] == "PASS" for a in ("H1", "H2", "H3", "H4")),
        "records": records,
    }
    (OUT / "gate2_results.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    print(json.dumps({a: {"red": round(analysis[a]["regulation"]["mean_reduction"], 3),
                          "red_ci": [round(x, 3) for x in analysis[a]["regulation"]["ci95"]],
                          "flex": round(analysis[a]["flexibility"]["mean_diff_trials"], 3),
                          "flex_ci": [round(x, 3) for x in analysis[a]["flexibility"]["ci95"]],
                          "surv": round(analysis[a]["R_survival"], 3),
                          "verdict": analysis[a]["verdict"]} for a in ("H1", "H2", "H3", "H4")}, indent=1))


if __name__ == "__main__":
    main()

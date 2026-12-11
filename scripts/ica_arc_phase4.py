"""ICARUS-ARC-01 Phase 4 execution harness (frozen package sha 7e74f05a).

Module-level controlled comparison on the 16-neuron synthetic testbed declared
in docs/ICARUS_ARC_PHASE4_PACKAGE.md. Execution authorized by user "continue"
on 2026-12-10 against that package digest. NOT the full 40,290-neuron
substrate. I0 baseline = Arc disabled; stock HebbianRule/V_CLIP for all
potentiative writes; interference/depression/decay operationalized as declared
in the protocol (decay pressure scaled by (1-kappa)).
"""
from __future__ import annotations

import json
import random
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy import stats as sstats

from fly.plasticity import HebbianRule, PlasticityConfig, Semantics
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc"
HEBB = PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP, w_max=766.0)
R_MAX, SIGMA_R, THRESH = 100.0, 5.0, 41.5
N_REPS = 16
SEED_RNG = 20261210
SEED_RANGE = (4_000_000, 4_010_000)
PRIOR_MAX = 3_530_000  # all prior Icarus seed spaces (incl. WP4-G1)

A_EDGES = [(0, 8), (0, 9), (1, 8), (1, 9)]
B_EDGES = [(2, 10), (2, 11), (3, 10), (3, 11)]
C_EDGES = [(6, 8), (6, 9), (7, 8), (7, 9)]
FIXED = {(8, 15): 1.0, (9, 15): 1.0, (10, 15): 1.0, (11, 15): 1.0,
         (12, 15): -0.5, (13, 15): -0.5}
CLASS_OF = {i: "exc" for i in range(14)} | {12: "inh", 13: "inh", 14: "exc", 15: "exc"}
N_NODES = 16


def seed_plan():
    rng = random.Random(SEED_RNG)
    reps, used = [], set()
    while len(reps) < N_REPS:
        s = rng.randrange(*SEED_RANGE)
        if s in used:
            continue
        if s <= PRIOR_MAX:
            raise RuntimeError(f"seed {s} in prior space")
        used.add(s)
        reps.append(s)
    order_rng = random.Random(SEED_RNG + 1)
    return reps, order_rng


class Net:
    """16-neuron synthetic testbed; stock HebbianRule for potentiative writes."""

    def __init__(self, cond: str):
        self.cond = cond
        if cond == "I0":
            self.arc = ArcRegulator(enabled=False)
        else:
            cfg = ArcConfig(
                enable_consolidation=cond != "I3",
                enable_homeostasis=cond in ("I1", "I3", "I4"),
                persistent_C=cond != "I4")
            self.arc = ArcRegulator(cfg)
        self.pristine = {e: 0.05 for e in A_EDGES + B_EDGES + C_EDGES} | dict(FIXED)
        self.w = dict(self.pristine)
        self.trial = 0

    def matrix(self):
        edges = sorted(self.w)
        return sparse.coo_matrix(
            (np.array([self.w[e] for e in edges]),
             (np.array([e[0] for e in edges]), np.array([e[1] for e in edges]))),
            shape=(N_NODES, N_NODES)).tocsr()

    def readout(self, edges):
        we = sum(self.arc.effective_weight(post, self.w[(pre, post)])
                 for pre, post in edges)
        return R_MAX * we / (we + SIGMA_R) if we > 0 else 0.0

    def activity_proxy(self, mean_rate):
        return sum(abs(self.arc.effective_weight(post, w))
                   for (pre, post), w in self.w.items()) * mean_rate / N_NODES

    def observe(self, rates, pairs):
        self.arc.observe_activity(rates)
        self.arc.update_eligibility(pairs)

    def acquire(self, edges, n_trials, rates_for, interference_edges=(), lambda_int=0.0):
        for _ in range(n_trials):
            rates = rates_for()
            pairs = [(pre, post, rates[pre], rates[post])
                     for pre, post in edges if rates[pre] > 0 and rates[post] > 0]
            self.observe(rates, pairs)
            raw = {(pre, post): HEBB.eta * rates[pre] * rates[post]
                   for pre, post, _, _ in pairs}
            self.arc.update_consolidation(raw)
            m = self.matrix()
            rule = HebbianRule(HEBB)
            for pre, post, x, y in pairs:
                factor = self.arc.attenuation_for((pre, post), raw[(pre, post)])
                rule.observe_rate_pair(pre, post, m, factor * x, y)
            old = dict(self.w)
            new_m = rule.apply(m)
            coo = new_m.tocoo()
            for r, c, v in zip(coo.row, coo.col, coo.data):
                self.w[(int(r), int(c))] = float(v)
            for pre, post, _, _ in pairs:
                self.arc.record_applied((pre, post), self.w[(pre, post)] - old[(pre, post)],
                                        self.w[(pre, post)] - self.pristine[(pre, post)])
            for e in interference_edges:
                k = self.arc.protection_for(e)
                self.w[e] *= (1.0 - lambda_int * (1.0 - k))
            self.trial += 1
            if self.trial % self.arc.config.N_episode == 0:
                self.arc.update_homeostasis(CLASS_OF)

    def blank(self, n_trials, decay_edges=(), lambda_decay=0.0):
        for _ in range(n_trials):
            self.observe({}, [])
            self.arc.update_consolidation({})
            for e in decay_edges:
                k = self.arc.protection_for(e)
                self.w[e] *= (1.0 - lambda_decay * (1.0 - k))
            self.trial += 1
            if self.trial % self.arc.config.N_episode == 0:
                self.arc.update_homeostasis(CLASS_OF)

    def depress(self, edges, n_trials, dw):
        """Contingency change (E): opposite-signed updates, attenuated per Arc,
        with V_CLIP zero-crossing freeze and w_max clip (testbed helper)."""
        for _ in range(n_trials):
            rates = {p: 200.0 for e in edges for p in e}
            self.observe(rates, [(pre, post, 200.0, 50.0) for pre, post in edges])
            self.arc.update_consolidation({e: dw for e in edges})
            for e in edges:
                factor = self.arc.attenuation_for(e, dw)
                w0 = self.w[e]
                new = w0 + factor * dw
                if (w0 < 0 < new) or (w0 > 0 > new):
                    new = 0.0  # V_CLIP zero-crossing freeze
                self.w[e] = float(np.clip(new, -HEBB.w_max, HEBB.w_max))
                self.arc.record_applied(e, self.w[e] - w0, self.w[e] - self.pristine[e])
            self.trial += 1


def acq_rates(edges, cue_rate=200.0, tgt_rate=50.0, rng=None):
    def f():
        def j(x):
            # per-rep, per-trial multiplicative jitter so paired repetitions
            # are statistically independent draws (no pseudoreplication)
            return x * (0.8 + 0.4 * rng.random()) if rng is not None else x
        r = {p: j(cue_rate) for e in edges for p in e}
        for pre, post in edges:
            r[post] = j(tgt_rate)
        r[4], r[5] = j(200.0), j(200.0)  # drive
        return r
    return f


def run_condition(cond, rep_seed):
    rng = random.Random(rep_seed)
    rec = {"condition": cond, "rep_seed": rep_seed}
    # ---------- Experiment A: synaptic stability ----------
    net = Net(cond)
    r_series = []
    for _ in range(40):
        net.acquire(A_EDGES, 1, acq_rates(A_EDGES, rng=rng))
        r_series.append(net.readout(A_EDGES))
    rec["A"] = {"clip_count": sum(1 for w in net.w.values() if abs(w) >= HEBB.w_max),
                "frac_edges_modified": sum(1 for e in A_EDGES if net.w[e] != net.pristine[e]) / len(A_EDGES),
                "max_weight": max(net.w[e] for e in A_EDGES),
                "R_final": r_series[-1],
                "R_std_last10": float(np.std(r_series[-10:])),
                "state_ok": True}
    # ---------- Experiment B: consolidation and retention ----------
    net = Net(cond)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    r_post = net.readout(A_EDGES)
    w_acq = sum(net.w[e] for e in A_EDGES)
    net.blank(30, decay_edges=A_EDGES, lambda_decay=0.05)
    r_blank = net.readout(A_EDGES)
    w_blank = sum(net.w[e] for e in A_EDGES)
    rec["B"] = {"R_post_acq": r_post, "R_after_blanks": r_blank,
                "weight_retention_frac": (w_blank / w_acq) if w_acq else 0.0}
    # ---------- Experiment C: interference resistance ----------
    net = Net(cond)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    net.acquire(B_EDGES, 20, acq_rates(B_EDGES, rng=rng),
                interference_edges=A_EDGES, lambda_int=0.1)
    rec["C"] = {"R_A_after_B": net.readout(A_EDGES), "R_B": net.readout(B_EDGES)}
    net.blank(10)
    rec["C"]["R_A_recovery"] = net.readout(A_EDGES)
    # ---------- Experiment D: homeostatic stability ----------
    net = Net(cond)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    r_pre = net.readout(A_EDGES)
    ei_series = []
    for ep in range(6):
        for _ in range(5):
            net.observe({i: 400.0 for i in range(14)}, [])
            net.trial += 1
        net.arc.update_homeostasis(CLASS_OF)
        from icarus_arc.metrics import ei_mass
        edges_list = [(pre, post, w) for (pre, post), w in net.w.items()]
        ei_series.append(ei_mass(net.arc.state, edges_list))
    a_pop_end = net.activity_proxy(400.0)
    net.blank(20)
    r_post_d = net.readout(A_EDGES)
    rec["D"] = {"A_pop_end": a_pop_end, "R_pre": r_pre, "R_post": r_post_d,
                "R_survival": (r_post_d / r_pre) if r_pre else 0.0,
                "ei_ratio_series": [m["ei_ratio"] for m in ei_series],
                "g_exc_mean": float(np.mean([v for v in net.arc.state.g.values()] or [1.0]))}
    # ---------- Experiment E: changed contingencies ----------
    net = Net(cond)
    net.acquire(A_EDGES, 20, acq_rates(A_EDGES, rng=rng))
    net.blank(10)
    adapt = None
    for t in range(1, 21):
        net.depress(A_EDGES, 1, -0.5)
        net.acquire(C_EDGES, 1, acq_rates(C_EDGES, rng=rng))
        if adapt is None and net.readout(C_EDGES) >= THRESH:
            adapt = t
    rec["E"] = {"trials_to_adapt": adapt if adapt is not None else 21,
                "R_A_final": net.readout(A_EDGES), "R_C_final": net.readout(C_EDGES)}
    return rec


def bca_ci(diffs, n_boot=10000, seed=12345):
    """Paired BCa 95% CI for the mean difference (pinned seed)."""
    d = np.asarray(diffs, float)
    n = len(d)
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, n), replace=True).mean(axis=1)
    theta = d.mean()
    z0 = sstats.norm.ppf((boots < theta).mean())
    # jackknife acceleration
    jk = np.array([(d.sum() - d[i]) / (n - 1) for i in range(n)])
    jm = jk.mean()
    num = ((jm - jk) ** 3).sum()
    den = 6.0 * (((jm - jk) ** 2).sum() ** 1.5)
    acc = num / den if den != 0 else 0.0
    def q(p):
        return sstats.norm.cdf(z0 + (z0 + sstats.norm.ppf(p)) / (1 - acc * (z0 + sstats.norm.ppf(p))))
    lo, hi = np.quantile(boots, [q(0.025), q(0.975)])
    return float(lo), float(hi)


def analyze(records):
    by = {c: [r for r in records if r["condition"] == c] for c in ("I0", "I1", "I2", "I3", "I4")}
    def col(cond, exp, key):
        return np.array([r[exp][key] for r in by[cond]], float)
    endpoints = {
        "B_retention": col("I2", "B", "R_after_blanks") - col("I0", "B", "R_after_blanks"),
        "C_interference": col("I1", "C", "R_A_after_B") - col("I0", "C", "R_A_after_B"),
        "D_homeostasis": col("I3", "D", "A_pop_end") - col("I0", "D", "A_pop_end"),
        "E_flexibility": col("I1", "E", "trials_to_adapt") - col("I0", "E", "trials_to_adapt"),
        "A_stability": col("I1", "A", "clip_count") - col("I0", "A", "clip_count"),
    }
    out = {}
    for name, d in endpoints.items():
        mean = float(d.mean())
        sd = float(d.std(ddof=1))
        if sd == 0.0:  # degenerate: constant paired differences
            lo = hi = mean
            p = 1.0 if mean == 0.0 else 0.0
        else:
            lo, hi = bca_ci(d)
            t, p = sstats.ttest_rel(d, np.zeros(len(d)))
            p = float(p)
        out[name] = {"n": len(d), "mean_diff": mean, "cohen_dz": mean / sd if sd > 0 else 0.0,
                     "ci95_bca": [lo, hi], "p_raw": p}
    # Holm-Bonferroni across the 5 primary endpoints
    names = sorted(out, key=lambda k: out[k]["p_raw"])
    m = len(names)
    prev = 0.0
    for i, name in enumerate(names):
        out[name]["p_holm"] = min(1.0, max(prev, (m - i) * out[name]["p_raw"]))
        prev = out[name]["p_holm"]
    return out


def main():
    t0 = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    reps, order_rng = seed_plan()
    records = []
    for seed in reps:
        conds = ["I0", "I1", "I2", "I3", "I4"]
        order_rng.shuffle(conds)
        for cond in conds:
            records.append(run_condition(cond, seed))
        print(f"rep seed {seed} done", flush=True)
    analysis = analyze(records)
    runtime = time.perf_counter() - t0
    results = {
        "package_sha256": "7e74f05ac879eb85eb7310b10f4ae56fb44d95b0b83bd2a6462288314b69b382",
        "execution_authorization": 'user "continue" 2026-12-10 against that package digest',
        "testbed": "16-neuron synthetic network (NOT the 40,290-neuron substrate)",
        "n_reps": N_REPS, "seeds": reps, "runtime_s": runtime,
        "records": records, "analysis": analysis,
    }
    (OUT / "phase4_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    metrics = {name: {k: v for k, v in a.items()} for name, a in analysis.items()}
    (OUT / "phase4_metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    print(json.dumps({k: {"mean": round(v["mean_diff"], 3), "dz": round(v["cohen_dz"], 3),
                          "ci": [round(x, 3) for x in v["ci95_bca"]],
                          "p_holm": round(v["p_holm"], 6)} for k, v in analysis.items()}, indent=1))
    print(f"runtime {runtime:.1f}s; records={len(records)}")


if __name__ == "__main__":
    main()

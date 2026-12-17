"""ARC-WP01 Workstream A — readout-discovery feasibility probe (v2, SVD ridge).

Post-hoc analysis of FROZEN benchmark records (benchmarks_v2/sugar_recruitment,
30 trials x 409-neuron per-trial rates, run-007 GRN-seeded depth-2 closure,
pre-learning baseline). Question: is the readout's (MN9_L, 10331) trial-level
output linearly decodable from the NON-readout population? If yes, information
is distributed and alternative readout candidates plausibly exist.

Leakage controls: train/test split DISJOINT BY SEED; lambda selected on an inner
validation slice of training seeds only; test evaluated ONCE per model. Controls:
shuffled-target (100 permutations), population-size curve, feature-selection
sensitivity. numpy-only, CPU-seconds (single SVD per feature set serves the whole
lambda grid). NOT a readout claim: post-hoc decoding establishes information
presence in recorded activity, nothing about biological recruitment (L4 untouched).
"""
import hashlib
import json
import random
from pathlib import Path

import numpy as np

SRC = Path("benchmarks_v2/sugar_recruitment")
READOUT = "10331"
TRAIN_SEEDS = set(range(1000, 1025))
TEST_SEEDS = set(range(1025, 1030))
LAMBDAS = [10.0 ** k for k in range(-1, 6)]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load():
    rows = [json.loads(l) for l in (SRC / "trials.jsonl").read_text().splitlines() if l.strip()]
    neurons = sorted({n for r in rows for n in r["per_neuron_rates_hz"]} - {READOUT})
    X, y, seeds = [], [], []
    for r in rows:
        rates = r["per_neuron_rates_hz"]
        X.append([rates.get(n, 0.0) for n in neurons])
        y.append(rates.get(READOUT, 0.0))
        seeds.append(r["seed"])
    return np.array(X), np.array(y), np.array(seeds), neurons


class SVDRidge:
    """Ridge on centered features via one economy SVD; lambda from a shared spectrum."""

    def __init__(self, Xtr, ytr):
        self.mu = Xtr.mean(0)
        self.ybar = float(ytr.mean())
        Xc = Xtr - self.mu
        yc = ytr - self.ybar
        U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
        self.U, self.s, self.Vt = U, s, Vt
        self.yc = yc

    def predict(self, X, lam):
        Xc = X - self.mu
        coef = self.Vt.T @ (self.s / (self.s ** 2 + lam) * (self.U.T @ self.yc))
        return Xc @ coef + self.ybar

    def best_lambda(self, Xva, yva):
        best, best_lam = -1e9, LAMBDAS[0]
        for lam in LAMBDAS:
            r = pearson(yva, self.predict(Xva, lam))
            if r > best:
                best, best_lam = r, lam
        return best_lam


def pearson(y, yhat):
    if np.std(yhat) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    return float(np.corrcoef(y, yhat)[0, 1])


def r2(y, yhat):
    den = max(float(np.sum((y - np.mean(y)) ** 2)), 1e-12)
    return float(1 - np.sum((y - yhat) ** 2) / den)


def fit_eval(Xtr, ytr, Xte, yte, n_val=5):
    """Inner validation on the last n_val training trials (seed-disjoint anyway)."""
    ridge = SVDRidge(Xtr[:-n_val], ytr[:-n_val])
    lam = ridge.best_lambda(Xtr[-n_val:], ytr[-n_val:])
    full = SVDRidge(Xtr, ytr)
    yhat = full.predict(Xte, lam)
    return yhat, lam


def main():
    X, y, seeds, neurons = load()
    tr = np.array([s in TRAIN_SEEDS for s in seeds])
    te = ~tr
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
    Xs = (X - mu) / sd
    Xtr, ytr, Xte, yte = Xs[tr], y[tr], Xs[te], y[te]

    yhat, lam = fit_eval(Xtr, ytr, Xte, yte)
    result = {
        "task": "predict MN9_L (10331) per-trial rate from NON-readout population (408 neurons)",
        "data": {"source": str(SRC / "trials.jsonl"), "sha256": sha256(SRC / "trials.jsonl"),
                 "manifest_sha256": sha256(SRC / "manifest.json"),
                 "trials": int(len(y)), "neurons": int(len(neurons)),
                 "train_seeds": "1000-1024 (25 trials)", "test_seeds": "1025-1029 (5 trials, disjoint)",
                 "record_type": "frozen pre-learning baseline benchmarks (FLY-BASE-001-era)"},
        "mn9l_train_range_hz": [float(ytr.min()), float(ytr.max())],
        "mn9l_test_range_hz": [float(yte.min()), float(yte.max())],
        "ridge_lambda": lam,
        "test_r2": r2(yte, yhat), "test_pearson_r": pearson(yte, yhat),
        "test_mae_hz": float(np.abs(yte - yhat).mean()),
    }
    rng = random.Random(20261217)
    shuf = []
    shuf_r = []
    for _ in range(100):
        perm = list(range(len(ytr)))
        rng.shuffle(perm)
        ys = ytr[np.array(perm)]
        m_yhat, _ = fit_eval(Xtr, ys, Xte, yte)
        shuf.append(r2(yte, m_yhat))
        shuf_r.append(pearson(yte, m_yhat))
    result["shuffled_control_r2_mean"] = float(np.mean(shuf))
    result["shuffled_control_r2_p95"] = float(np.percentile(shuf, 95))
    result["shuffled_control_pearson_r_median"] = float(np.median(shuf_r))
    result["shuffled_control_pearson_r_p95"] = float(np.percentile(shuf_r, 95))
    result["test_r_beats_shuffled_95pct"] = bool(result["test_pearson_r"] > np.percentile(shuf_r, 95))
    result["metric_note"] = "Pearson r is the primary metric (target range 79-85 Hz makes R2 noise-dominated on 5 test trials); R2 reported for completeness"
    curve = {}
    for k in [5, 10, 25, 50, 100, 200, 408]:
        rs = []
        for _ in range(30):
            idx = rng.sample(range(len(neurons)), k)
            yh, _ = fit_eval(Xtr[:, idx], ytr, Xte[:, idx], yte)
            rs.append(pearson(yte, yh))
        curve[str(k)] = {"pearson_r_median": round(float(np.median(rs)), 3),
                          "iqr": [round(float(np.percentile(rs, 25)), 3),
                                   round(float(np.percentile(rs, 75)), 3)]}
    result["population_size_curve_r"] = curve
    cors = sorted(((abs(pearson(ytr, Xtr[:, j])), pearson(ytr, Xtr[:, j]), j, neurons[j])
                    for j in range(len(neurons))), key=lambda t: -t[0])
    result["top10_neurons_by_train_corr"] = [{"body_id": n, "r": round(c, 3)} for _, c, _, n in cors[:10]]
    result["n_neurons_train_r_gt_0.5"] = int(sum(1 for a, _, _, _ in cors if a > 0.5))
    result["n_neurons_train_r_gt_0.3"] = int(sum(1 for a, _, _, _ in cors if a > 0.3))
    top25 = [j for _, _, j, _ in cors[:25]]
    yh25, _ = fit_eval(Xtr[:, top25], ytr, Xte[:, top25], yte)
    result["top25_by_train_corr_test_r"] = pearson(yte, yh25)

    out = Path("results/arc_wp01")
    out.mkdir(parents=True, exist_ok=True)
    (out / "readout_probe_result.json").write_text(json.dumps(result, indent=1))
    slim = {k: v for k, v in result.items() if k != "population_size_curve_r"}
    print(json.dumps(slim, indent=1))
    print("population_size_curve_r:", json.dumps(curve))


if __name__ == "__main__":
    main()

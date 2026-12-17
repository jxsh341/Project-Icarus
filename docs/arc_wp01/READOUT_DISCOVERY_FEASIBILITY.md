# ARC-WP01 / Workstream A — Readout Discovery Feasibility Report

**Claim category:** Newly analysed from existing records (probe results) + Proposed architecture (full panel). Nothing here claims L4 resolution.

## 1. Data inventory (exact sources)

| Dataset | Contents | Per-neuron data | Suitable for post-hoc decoding |
|---|---|---|---|
| `benchmarks_v2/sugar_recruitment/trials.jsonl` (sha256 `bc048d1a6c3e823ea2afe7115eb21c4404abedf084d47fdfac51432be8ad0196`) | 30 trials, seeds 1000–1029, 1000 ms, sugar-driven recruitment on the GRN-seeded depth-2 closure (run-007, NT-signed) | **Yes — per-neuron rates, 409–481 active neurons/trial, incl. MN9_L (10331)** | **Yes — primary** |
| `benchmarks_v2/stimulus_response/trials.jsonl` | 30 trials, direct stimulation of 17 GRNs | 2 active neurons/trial | Marginal (no population) |
| `benchmarks_v2/circuit_propagation`, `spontaneous` | hop summaries / silence | none | No |
| `results/phase7b/P1_VERDICT.json`, `phase7e1/E1_VERDICT.json`, `phase7p3/P3_VERDICT.json`, `phase7p4/P4_VERDICT.json` | summary statistics + footprints (rates, floor fractions) — **no population vectors** | no | No (summary-only) |
| `results/ica_arc/arc03/p3_telemetry/` | FANC per-neuron rates, 5 stages × 8 runs, watched set 203+ | Yes (FANC) | Out of scope — P3/FANC work is closed; not reopened |
| `results/phase4/wp_l4b_confirm`, `results/phase6/wp_l6a`, `wp_l6b` | structural/erasure records | no | No |

**Material limitation (reported, not silently substituted):** no frozen record contains per-neuron population activity of an **acquired** (post-learning) run-007 state. The feasibility probe therefore runs on the pre-learning baseline. A full readout panel on acquired states requires a new preregistered recording pass (proposed in §5; not executed — no new experiments under WP01).

## 2. Feasibility probe (executed, this branch)

**Question:** is the validated readout's (MN9_L, 10331) trial-level output linearly decodable from the **non-readout** population? If yes, information about the readout's output is distributed, and alternative readout populations plausibly exist.

**Method** (`scripts/arc_wp01_readout_probe.py`, numpy-only, single SVD per feature set): ridge regression, λ ∈ {0.1…10⁵} selected on an inner validation slice of training seeds only; **train seeds 1000–1024 (25 trials) / test seeds 1025–1029 (5 trials) — disjoint by seed**; features standardized on train statistics. Primary metric Pearson r (MN9_L range 79–85 Hz makes R² noise-dominated on 5 test trials; R² reported for completeness). Controls: shuffled-target (100 permutations, identical pipeline), population-size curve (5→408 neurons × 30 draws), per-neuron redundancy ranking, feature-selection sensitivity.

## 3. Results

| Measurement | Result |
|---|---|
| Full population (408 neurons, MN9_L excluded) | test **r = 0.986**, MAE 1.55 Hz, R² = 0.061 |
| Shuffled-target control | r median 0.139, p95 0.921 → **test r beats p95 (flagged, small-n caveat below)** |
| Population-size curve (median test r) | 5: 0.41 · 10: 0.80 · 25: 0.79 · 50: 0.84 · 100: 0.91 · 200: 0.94 · 408: 0.99 |
| Redundancy | only **4 neurons** with train r > 0.5; **80** with r > 0.3 |
| Feature-selection sensitivity | top-25-by-train-correlation test r = **0.469** ≪ random-200 (0.944) |

**Findings (all "newly analysed from existing records"):**
1. **The readout's output is linearly decodable from the non-readout population** (r = 0.986, MAE 1.55 Hz on ~6 Hz of trial-to-trial variation). Information about the readout's state is distributed, not private to MN9_L.
2. **The representation is strongly distributed:** no small neuron set carries it — univariate top-25 selection *underperforms* random larger subsets, and the size curve rises monotonically to the full population. Any readout-panel design should be population-level, not single-neuron substitution.
3. **Small-n caveat (binding honesty):** the test set is 5 trials and the shuffled p95 is high (0.921) — the r-beats-control flag is weak evidence on its own. The monotone size curve and the breadth of moderate correlations are the robust parts of this result.
4. **What this does NOT establish:** that the network itself would *recruit* any alternative output pathway (the FANC recruitment bottleneck, P3, shows recruitment and decodability are different things); that any candidate readout passes the biological V-gates (structural reach + above-baseline response + calibration); that decoding transfers to acquired states. Post-hoc decoding ≠ functional readout. L4 is untouched.

## 4. Candidate populations for the future panel

From the probe's correlation structure (train r > 0.3, n = 80): candidates to screen first include 10643, 12955, 11935, 556023, 11450, 10032, 57803, 11386 (positive) and 16222, 800174 (negative correlates — sign matters for any output pathway). All are within the GRN-seeded depth-2 closure. **Screening them against the V1–V6 gates requires new preregistered acquired-state recordings** — proposed, not run.

## 5. Proposed full readout-panel protocol (outline; requires separate preregistration + authorization)

1. **Recordings:** acquire-state population snapshots (all neurons' per-trial rates) during/after standard GNG521 acquisition on ≥ 8 frozen seeds — same harness as Phase 5/7, with per-neuron telemetry added passively (P3's non-interference recipe: Observation-only rates, state-hash guards, no RNG consumption).
2. **Panel:** ridge/linear probes per candidate population (≥ 10 populations × the V-gate-eligible ones), targets = {acquired vs naive classification, cue-identity decoding, MN9_L-rate prediction}.
3. **Splits:** seed-disjoint train/validation/test as here; shuffled-label + population-size controls mandatory.
4. **Gates:** any candidate promoted only through the existing V1–V6 sequence with frozen thresholds — decoding accuracy is necessary, not sufficient.
5. **Incident classes defined up front** (per the binding protocol-design rules): launch failures, inventory completion, leakage checks (probes must never see test seeds during λ selection).

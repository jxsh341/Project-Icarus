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

## 4b. Correction pass (2026-12-17, reviewer items 1–4; v1 numbers preserved above, not overwritten)

Full corrected output: `results/arc_wp01/readout_probe_result_v2.json` (script `scripts/arc_wp01_readout_probe_v2.py`).

1. **r vs R² resolved (not contradictory):** test target variance is only 4.3 Hz²; residual variance 1.04 Hz². High r (0.986) with low R² (0.061) means correct ordering with a ~1.55 Hz scale/offset mismatch against a ~3.5–4.3 Hz spread. Test bootstrap: **r CI95 [0.961, 1.0] is robust; R² CI95 [−9.1, 0.53] is not estimable at n = 5.** R² is therefore reported as unstable at this sample size, r as the primary metric — with the rank-correspondence/absolute-prediction distinction stated explicitly.
2. **Feature-selection comparison corrected:** v1 compared top-25 (r = 0.469) against random-**200** (0.944) — different subset sizes. Matched **random-25** (30 draws): median r = **0.774**, IQR [0.408, 0.915]. **Top-25 univariate selection shows no advantage over matched random selection** (0.469 is inside the random IQR). The v1 "≪" claim is withdrawn; the substantive conclusion survives in corrected form — univariate selection adds nothing over random subsets of the same size, and both are dominated by larger populations.
3. **Population-size curve corrected:** v1's "monotone" description is withdrawn. Corrected medians (v2 draw stream, bootstrap CI95): 5: 0.714 [0.66, 0.80] · 10: 0.691 [0.50, 0.81] · 25: 0.773 [0.58, 0.84] · 50: 0.804 [0.74, 0.85] · 100: 0.866 [0.84, 0.91] · 200: 0.960 [0.95, 0.97] · 408: 0.979 [0.98, 0.98]. Point estimates are **non-strictly-monotonic** (5→10 dip) with CI-overlapping middle range; the robust statement is a broad increasing trend toward the full population. (v1/v2 medians differ slightly — same estimator, different random draw streams; both within each other's CIs.)
4. **Uncertainty estimates added:** bootstrap-over-test-trials CIs for r and R² (above) plus bootstrap CIs per curve point. The 5-trial test set remains the binding limitation: **the result is preliminary until more test seeds exist.**
5. **Contemporaneous-decoding boundary:** unchanged and reaffirmed — same-trial population activity predicting the same-trial readout output establishes information availability only (the reviewer's three-level distinction is recorded in `WP01_REVIEW_RECORD.md`).

## 4c. Manifest identity reconciliation (reviewer item 4 — diagnosis only, frozen manifest NOT modified)

**Anomaly (verified):** `benchmarks_v2/sugar_recruitment/manifest.json` records `"benchmark": "stimulus_response"` with 17 stimulated neurons — inconsistent with the dataset it describes.

**Diagnosis (source-level):** generator label bug in `scripts/wp8_benchmarks_v2.py` **line 141** — the sugar_recruitment block passes the benchmark name string `"benchmark_stimulus_response"` (copy-pasted from the stimulus_response block directly above it) into `run_benchmark_checkpointed`; `save_benchmark` then writes `result.benchmark` into the manifest. Everything else in that block is correct and distinct: the **sugar closure** (`matrix7`/`nodes7`, not the stimulus_response subgraph), **17 sugar-GRN stimuli** (`sugar_ids`, not the 2-neuron SEED_IDS), and behavior in the documented 79–85 Hz MN9_L band.

**Verdict:** the **trials data is confirmed genuine sugar-recruitment**; the manifest's benchmark label is invalid (cosmetic, generator-side). **The frozen manifest is deliberately left unmodified** (provenance preservation); the generator line is flagged for correction in any future benchmark regeneration. The four manifest files are distinct by hash — only the label field is wrong.

## 5. Proposed full readout-panel protocol (outline; requires separate preregistration + authorization)

1. **Recordings:** acquire-state population snapshots (all neurons' per-trial rates) during/after standard GNG521 acquisition on ≥ 8 frozen seeds — same harness as Phase 5/7, with per-neuron telemetry added passively (P3's non-interference recipe: Observation-only rates, state-hash guards, no RNG consumption).
2. **Panel:** ridge/linear probes per candidate population (≥ 10 populations × the V-gate-eligible ones), targets = {acquired vs naive classification, cue-identity decoding, MN9_L-rate prediction}.
3. **Splits:** seed-disjoint train/validation/test as here; shuffled-label + population-size controls mandatory.
4. **Gates:** any candidate promoted only through the existing V1–V6 sequence with frozen thresholds — decoding accuracy is necessary, not sufficient.
5. **Incident classes defined up front** (per the binding protocol-design rules): launch failures, inventory completion, leakage checks (probes must never see test seeds during λ selection).

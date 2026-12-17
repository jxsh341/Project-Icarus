# ARC-WP01 — Evidence and Provenance Register

**Branch:** `arc-wp01-readout-consolidation` (worktree `C:/Users/user/arc-wp01-worktree`)
**Branched from:** main @ `0b912b6` ("README: ARC independent-substrate programme section added")
**Production main:** untouched (no merge).

## 1. Source material used (exact identities)

| Item | Identity | Used for |
|---|---|---|
| Frozen benchmark record (primary A data) | `benchmarks_v2/sugar_recruitment/trials.jsonl` — sha256 `bc048d1a6c3e823ea2afe7115eb21c4404abedf084d47fdfac51432be8ad0196` | Workstream A probe |
| Benchmark manifest | `benchmarks_v2/sugar_recruitment/manifest.json` — sha256 `4cd65e510dcde1ac9c15df72330ef7925b199f28613f1238e2d604e33219ff09` | provenance of the subgraph (run-007, GRN-seeded depth-2 closure, NT-signed, WP6c substrate) |
| Phase 7 verdicts (summary stats; no population vectors) | `results/phase7b/P1_VERDICT.json`, `results/phase7e1/E1_VERDICT.json`, `results/phase7p3/P3_VERDICT.json`, `results/phase7p4/P4_VERDICT.json` (all as of main `0b912b6`) | interleaving diagnosis (C), capability ledger (E) |
| Programme record | `docs/ICARUS_ARC_PROGRAMME_STATUS.md` @ `0b912b6` | L-ladder, recruitment bottleneck, standing boundaries |
| P1 integrity determination | `docs/ICARUS_ARC_P1_EXECUTION_INTEGRITY_DETERMINATION.md` @ `0b912b6` | claim-category ledger (E) |
| FANC terminal records | `results/ica_arc/arc03/p3_telemetry/` (digest decea6d4, commit 9220846 on main) | NOT analysed — listed as available-but-out-of-scope (P3/FANC closed) |
| Substrate source (read-only reference) | `fly/` @ `0b912b6` — `fly/api.py` (FROZEN_PLASTICITY η=1e-4, V_CLIP, w_max=766; LearningController), `fly/dynamics/lif.py` (LIFParams), `fly/plasticity` (guard 150k) | design grounding for B/C/D |
| run-007 snapshot | `data/processed/neuprint_snapshots/run-007` (pristine hash `384406e9278ae0c0` — verified unchanged; never opened for write) | grounding |

## 2. Outputs generated (all on this branch only)

| Output | Path | Category label |
|---|---|---|
| Dataset profile | `scripts/arc_wp01_dataset_profile.py` → stdout | newly analysed from existing records |
| Readout probe | `scripts/arc_wp01_readout_probe.py` → `results/arc_wp01/readout_probe_result.json` | newly analysed from existing records |
| Readout feasibility report | `docs/arc_wp01/READOUT_DISCOVERY_FEASIBILITY.md` | newly analysed + proposed architecture |
| Tag-and-capture design | `docs/arc_wp01/TAG_AND_CAPTURE_DESIGN.md` | proposed architecture |
| Replay design | `docs/arc_wp01/REPLAY_DESIGN.md` | newly analysed (P4 diagnosis) + proposed architecture |
| Homeostasis/neuromodulation comparison | `docs/arc_wp01/HOMEOSTASIS_NEUROMODULATION_COMPARISON.md` | newly analysed + proposed architecture |
| Commercial assessment | `docs/arc_wp01/COMMERCIAL_OPPORTUNITY_ASSESSMENT.md` | demonstrated-by-evidence ledger + untested hypotheses |
| Technical report (umbrella) | `docs/arc_wp01/ARC_WP01_TECHNICAL_REPORT.md` | all categories, labelled inline |

## 3. Suitability determinations

- `benchmarks_v2/sugar_recruitment/trials.jsonl`: **verified suitable** (per-neuron rates, 30 trials, MN9_L present; pre-learning baseline — limitation recorded).
- `benchmarks_v2/stimulus_response/trials.jsonl`: **marginal** (2 active neurons/trial — insufficient population).
- `benchmarks_v2/circuit_propagation`, `spontaneous`: **not suitable** (no per-neuron vectors).
- Phase 7 verdicts: **not suitable** for population decoding (summary-only) — reported rather than substituted, per WP §8.
- FANC P3 telemetry: suitable in principle but **out of scope by governance** (P3/FANC closed; not reopened).

## 4. Resource accounting

Probe ≈ 2 min CPU (numpy, single-core SVD); no GPU; no memory-intensive jobs; no network access; no operational system contact.

## 5. Known limitations of this package

- No frozen acquired-state population records → Workstream A's panel is proposed, not executed.
- Probe n = 30 trials (5 test) — feasibility evidence, not a readout claim.
- Designs (B1/C/D) are unimplemented by mandate; implementation estimates are engineering projections, not measurements.
- Nothing in this package is independently reproduced externally.

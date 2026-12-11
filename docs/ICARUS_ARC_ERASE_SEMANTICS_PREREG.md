# ICARUS-ARC — Preregistered Erase Semantics under Consolidation (FROZEN — NOT EXECUTED)

**Purpose:** define and preregister the expected semantics of erase for consolidated associations BEFORE any consolidated-erase operational test. Execution is NOT authorized by this document. Restricted I2 activation remains ACTIVE; this preregistration does not expand it.

Machine-readable twin: `results/ica_arc/erase_semantics_protocol.json`; digest in `erase_semantics_manifest.json`.

## 1. Four distinct operations (never conflated)

| Operation | Definition | What it does NOT do |
|---|---|---|
| **E1 — Erase the association** | Apply the validated P3/P5 rank-targeted decay to the association's footprint (amount a ∈ [0,1], 25·a cycles, W_EPS snap) while consolidation protection is ACTIVE. Decay is scaled by (1−κ) per edge, κ = kappa_max·C. | Does not clear C, M, or the sidecar; does not guarantee readout below threshold. |
| **E2 — Clear consolidation protection** | Drive C below threshold on the footprint (authorized deconsolidation action: set C = 0 and M = 0 on the footprint edges, recorded as an explicit operation, not an emergent policy). | Does not change synaptic weights; the association remains until E1 is applied. |
| **E3 — Clear sidecar state** | Delete/reset the Arc sidecar (or load a pristine sidecar). | Does not change weights or retrieval by itself; if C/M were nonzero, their protection ceases to apply. |
| **E4 — Verify non-recovery** | Post-erase `present_cue` readout < 41.5 Hz AND wrong-cue control < 41.5 Hz AND non-footprint weight hash unchanged, verified immediately and after 10 further trials of any authorized workload (no spontaneous recovery). | A single below-threshold probe alone is not E4. |

**Expected order for a full operational erasure:** E2 → E1 → E4 (E3 optional housekeeping). E1 alone is expected to leave a consolidated association retrievable at partial erase amounts — that is protection working, not an incident; it becomes an incident only if it contradicts the preregistered expectations below.

## 2. Preregistered expectations (per condition)

Setup: validated 20-trial + sugar-drive acquisition of GNG521 [15957,16327] under I2 (κ ≈ 0.885–0.891 measured). Erase = existing validated rank-targeted decay, amount a = 1.0 (25 cycles). Let r_base = residual footprint weight fraction after identical erase with protection inactive (κ = 0), and r_prot = residual with protection active.

| Condition | Expected residual | Expected post-erase readout | E4 verdict |
|---|---|---|---|
| C1: E1 only (protection active) | r_prot = r_base^(1−κ) ≥ r_base | May remain ≥ 41.5 Hz — **protection, not an incident** | Non-recovery NOT expected; if readout < 41.5 Hz despite r_prot > r_base, report as unexpected |
| C2: E2 → E1 (protection cleared first) | r_base | < 41.5 Hz | Non-recovery EXPECTED; readout ≥ 41.5 Hz = incident (`unexpected_persistence_after_deprotected_erase`) |
| C3: E3 only (sidecar cleared) | unchanged weights | ≥ 41.5 Hz (association intact, protection gone) | Retrieval expected to persist; subsequent E1 must then behave as C2 |
| C4: detached baseline erase (comparator) | r_base | < 41.5 Hz | Matches C2; any mismatch between C2 and C4 = blocking defect |

Binding controls for every condition: wrong-cue (GNG557 [12595]) < 41.5 Hz; non-footprint weight hash unchanged; sidecar state hash recorded before/after each operation; guard silent (any firing = GUARD_FAILURE, aggregate capped); detach flush verified at run end.

## 3. Execution design (when separately authorized)

- n = 4 independent runs per condition, seeds `random.Random(20261213)`, range 4_800_000–4_810_000, disjoint from ALL prior spaces (≤3.53M, 4.0M–4.01M, 4.1M–4.11M, 4.2M–4.21M, 4.4M–4.7M activation/series) and within-draw; asserted before any trial.
- Per-run JSON records + aggregate `results/ica_arc/erase_semantics_results.json`; artefacts force-added to git; incidents appended to `incidents.jsonl`; any incident suspends activation.
- Analysis: per-condition expected-vs-observed table with exact residuals and readouts; no inferential statistics required (deterministic mechanistic expectations); any divergence from C2/C4 equivalence is a blocking defect, not a new finding.
- **No changes to erase implementation, consolidation parameters, or validated P3/P5 semantics are authorized by this preregistration.** E2's explicit C/M clearing is an operator action recorded per run; it introduces no new emergent decay/interruption policy.

## 4. What this preregistration establishes and excludes

Establishes: the four operations, their order, expected outcomes, and incident classifications for consolidated erase. Excludes: any execution, any claim that erasure is irreversible beyond E4's defined checks, homeostasis, full regulator, and any expansion of the restricted activation scope.

## 5. Authorization record

Prepared 2026-12-11 at the reviewer's recommendation ("prioritize preregistering erase semantics before attempting consolidated erase"). **Execution requires separate authorization naming this document and the protocol digest in `erase_semantics_manifest.json`.**

# SIR Research Dossier — Project Icarus: Evidence Register

**Repository:** `fly-cognition` (baseline commit `8a757c7`, clean tree)  
**Method:** Every significant claim in `SIR_RESEARCH_DOSSIER_ICARUS.md` is itemized below with source file, experiment artefact, commit hash, test/validation, and one of six evidence classifications:

1. **Experimentally demonstrated** — measured outcome from a tracked experiment.
2. **Implemented but not experimentally demonstrated** — code exists; no experiment run.
3. **Partially demonstrated** — bounded regime only; generalization not claimed.
4. **Proposed** — specified but never executed.
5. **Not demonstrated** — explicitly absent; no claim made.
6. **Negative or rejected result** — measured outcome that falsifies the claim.

| # | Claim | Source file | Artefact | Commit | Test/validation | Classification |
|---|---|---|---|---|---|---|
| C-1 | Substrate: run-007 snapshot, 40,290 neurons, 336,245 signed edges, MaleCNS v0.9 | `data/processed/neuprint_snapshots/run-007/metadata.json` | Snapshot + `docs/TECHNICAL_REPORT.md` §1 | `8a757c7` | Counts re-derived from snapshot artifacts; programmatic audit 50 checks + 18 claims, 0 failures | 1 — Experimentally demonstrated |
| C-2 | LIF dynamics exact-integration, Shiu et al. equations | `fly/dynamics/lif.py` | Reference `data/raw/reference/shiu_model.py` | `0023db7` era (WP3) | Structural + dynamical validation layers pre-learning | 2 — Implemented, referenced |
| C-3 | Innate feeding boundary: MN9_L ≥41.5 Hz iff sugar present, bitter absent | `docs/TECHNICAL_REPORT.md` §1 | 121-condition grid (11×11 rates) | `8a757c7` | 121/121 grid conditions | 1 — Experimentally demonstrated |
| C-4 | Dopamine broadcast refuted: 1,449 consensusNt DA neurons, 796 out-edges, zero direct DA to trained circuit | `docs/TECHNICAL_REPORT.md` §1, §4 | DA census re-derived from frozen metadata | `0dba55e` (erratum 2026-11-04) | Erratum replaced vacuous check with re-derivation; audit 0 failures | 1 — Experimentally demonstrated (negative claim) |
| C-5 | Bounded associative learning, cue→1-hop, Hebbian V_CLIP | `fly/plasticity.py`, `fly/api.py` `acquire()` | P2 verdict `P2_VERDICT.json` | `3ac98a8` / `48c73b2` | PASS 8/8, frozen seeds, harness sha pinned | 1 — Experimentally demonstrated (bounded regime) |
| C-6 | Cue-selective retrieval | `fly/api.py` `present_cue()` | E1 verdict; ICA-M1-1 Phase C | `3575564` / `8a757c7` | E1 PASS 4/4; wrong-cue 0.0 Hz control | 1 — Experimentally demonstrated |
| C-7 | Hash-level retention across blank trials | `results/ica_m1/association.json` (n=1) | `assoc_43313db60de5` footprint | `8a757c7` | 5 blank trials, hash unchanged | 1 — Experimentally demonstrated (n=1) |
| C-8 | Certified forgetting (L6a oracle) | `results/phase6/wp_l6a/oracle_report.json` | FR 44/44, LOO 1.000 | `9806427` | 11/11 PASS; amendment A2 pinned | 1 — Experimentally demonstrated |
| C-9 | Selective erasure, zero collateral | `results/phase7p4b/P4B_VERDICT.json` | A erased 4/4; B footprint bit-unchanged | `3ac98a8` | PASS 4/4, Amendment B1 (20-trial dose) | 1 — Experimentally demonstrated |
| C-10 | Graded unlearning | `results/phase7p3/P3_VERDICT.json` | τ sweep 0.5–4 × 4 reps | `69da62d` | PASS 16/16; floor fraction = analytic | 1 — Experimentally demonstrated |
| C-11 | Rank-targeted forgetting (Exp B) | `results/phase6/wp_l6b/EXP_B_VERDICT.json` | GNG521 MIXED 7+1; GNG380 POSITIVE-BOUNDARY | `ab5f10f` / `935312d` | 8 train + 10 probe seeds | 1 — Experimentally demonstrated (mixed) |
| C-12 | Closed-loop conditioning (E1) | `fly/embodiment/` at `64c1aa3` | `results/phase7e1/E1_VERDICT.json` | `93c3590` / `3575564` | PASS 4/4; control bit-pristine 4/4 | 1 — Experimentally demonstrated |
| C-13 | Stability guard silent in-regime | `fly/plasticity.py` `PlasticityGuard` (150,000 spikes/trial) | All Phase 4–7 verdicts | `8a757c7` | 0 guard events in P2/P3/P4b/E1 reps | 1 — Experimentally demonstrated |
| C-14 | Reversal learning fails (GNG521 feed→withhold) | `docs/TECHNICAL_REPORT.md` §3 | 25-edge carrier; all weight deltas positive | `0dba55e` era | Potentiative-only rule measured | 6 — Negative result |
| C-15 | Held-out learnability predictor fails | `results/phase7b/P1_VERDICT.json` | Held-out pairs GNG557/GNG610/GNG491 | `be5466b` era | NEGATIVE-ACQUISITION (4/6 pairs fail) | 6 — Negative result |
| C-16 | Full-drive acquisition fires guard | `docs/M1_REAL_SUBSTRATE_QUALIFICATION_STATUS.md` | 163,356 > 150,000 spikes | Stage 1 blocker | Recorded, not retried | 6 — Recorded blocker |
| C-17 | Location cues separable (ICA-M1-1 Phase B) | `docs/ICA_M1_REPRESENTATIONAL_SEPARABILITY.md` | `results/ica_m1/separability.json` | `8a757c7` | 18 probes; pairwise cosine/Jaccard 0.0; repeatability ≥0.9991 | 1 — Experimentally demonstrated |
| C-18 | Location association acquired & retrieved (ICA-M1-1 Phase C, n=1) | `docs/ICA_M1_LOCATION_ASSOCIATION_PROTOCOL.md` | `results/ica_m1/association.json` | `8a757c7` | 25 edges; 84.0 Hz vs 41.5 Hz; wrong-cue 0.0; hash stable 5 blanks | 1 — Experimentally demonstrated (n=1 exploratory) |
| C-19 | n=8 location replication | `docs/ICA_M1_N8_EXECUTION_REPORT.md` (commit `fbdfa3f`) | Raw JSONs `n8_rep00..07.json`, `n8_results.json` — **deleted/unrecoverable** | `fbdfa3f` (recovered on branch `recovery/wp4-g1` @ `21e7686`) | Report claims PASS 8/8, CP [0.631,1.0]; **raw evidence unavailable; authorization unresolved** | 4 — Proposed protocol recovered; historical report retained, **not confirmatory** |
| C-20 | n=8 corrected protocol | `docs/ICA_M1_N8_REPLICATION_PROTOCOL.md`, `scripts/ica_m1_n8_protocol.py` | Protocol hash `54e380d91bcd376a…`; 44 tests | `6fd6c5a` → `be5466b` | 44/44 tests pass; 12/12 protocol checks pass; hash reproducible | 2 — Implemented, validated, never executed |
| C-21 | Single MN9_L readout (one channel) | `fly/api.py:42` `RETRIEVAL_HZ = 41.5` | ICA-M1-1 Phase A audit | `8a757c7` | Architectural fact; coded | 2 — Implemented |
| C-22 | Innate MN9 activity ≠ learned retrieval | GNG318 [524428] innate 72–79 Hz | `results/ica_m1/probes.jsonl` | `8a757c7` | Control measured in Phase B | 1 — Experimentally demonstrated (control) |
| C-23 | No general reasoning / multi-hop / planning / episodic memory | `docs/ICARUS_COGNITIVE_READINESS.md` | Capability inventory, investigation 5 & 8 | `a9cc800` | Read-only audit at `7657c5e`; no battery exists | 5 — Not demonstrated |
| C-24 | No complete full-simulation-state recovery | `fly/dynamics/lif.py:141` (per-call stateless) | Checkpoint tests (weights+config+learning state only) | `d638b1b` | Segmented-vs-continuous untested | 5 — Not demonstrated |
| C-25 | Trial-boundary restoration supported | `fly/api.py` checkpoint save/load | 10 API contract tests | `d638b1b` | 10 contract tests pass | 1 — Experimentally demonstrated |
| C-26 | ALS/Icarus integration boundary | `docs/ICARUS_COGNITIVE_READINESS.md` §A | No ALS/Icarus repo changes | — | Icarus repo only | 5 — Not demonstrated (by design) |
| C-27 | Full test suite green | `tests/` (206 files) | `pytest` 206/206 (48c73b2 era) → 181/181 (02991f2) | `02991f2` / `8a757c7` | 206 passed, 297.80s | 1 — Experimentally demonstrated |
| C-28 | **External corroboration of C-3's structure** — the taste boundary (sugar on, bitter off, Ir94e off, water silent) is independently reported on a different connectome, substrate construction and scale | arXiv:2610.33881v2 (Minnick et al., UCSC) — BANC, 172,433 LIF neurons, untuned published brain-model parameters | Paper's taste pathway: sugar drives MN9 (1.9 Hz); bitter suppresses it (0.76 / 0.02 Hz); **Ir94e drives it to 0 Hz**; water silent (2.6 / 2.4 Hz); rewired twin 0 Hz | `8a757c7` (this register) | Cross-checked against `results/phase2/WP0_BASELINE.md` (Ir94e 82→2–8 Hz, mean 5.2), `docs/WP9_BEHAVIOURAL_BASELINE.md` (81.3 Hz sugar → 0.0 bitter), `docs/FLY_LEARN_001_DECISIONS.md` (water: no MN9_L expression, silent 5/5) | **1 — Externally corroborated (structure only).** Does **not** corroborate the 41.5 Hz threshold, which is this substrate's parameterisation; absolute rates (1.9 Hz vs 81.3 Hz) do not transfer between substrates |

### Evidence classification summary

| Class | Count | Meaning |
|---|---|---|
| 1 — Experimentally demonstrated | C-1, C-3, C-4, C-5, C-6, C-7, C-8, C-9, C-10, C-11, C-12, C-13, C-17, C-18, C-22, C-25, C-27 | Measured outcomes |
| 1 — Externally corroborated | C-28 | **Structure corroborated by independent published work (arXiv:2610.33881v2); the threshold is not.** Addendum 2026-12-05, `docs/PRIOR_ART_MEMO.md` |
| 2 — Implemented but not experimentally demonstrated | C-2 (referenced), C-21 (architectural fact), C-20 (protocol validated, never run) | Code exists, experiment scope-limited |
| 3 — Partially demonstrated | — | (bounded-regime results carry class 1 with regime noted) |
| 4 — Proposed | C-19 (n=8 execution recovered as historical report only) | Specified; execution not confirmed as evidence |
| 5 — Not demonstrated | C-23, C-24, C-26 | Explicitly absent |
| 6 — Negative or rejected result | C-14, C-15, C-16 | Measured failures preserved |

### Provenance notes

- Baseline `main` = `8a757c7`, matches `origin/main`; no working-tree changes.
- `docs/` additions (this dossier pair + completion report) committed at `8a757c7`+`recovery/wp4-g1` descendants; no file under `fly/` modified by any WP2 deliverable.
- Recovered WP4-G1 branch `recovery/wp4-g1` @ `21e7686`; bundle backup verified at `C:/Users/user/backups/fly-cognition-recovery-wp4g1-21e7686.bundle`.
- The historical n=8 report (`fbdfa3f`) is preserved as non-confirmatory evidence: raw JSONs unrecoverable locally, execution authorization unresolved. Per WP2 §6, it is not promoted to confirmatory evidence and the Hybrid Stage 2 verdict is unchanged.
- **Addendum 2026-12-05.** Three connectome-substrate papers (arXiv:2610.10014, arXiv:2610.33881v2, arXiv:2611.09930) were examined in full after this register was written; `docs/PRIOR_ART_MEMO.md` carries the dated addendum and `SIR program/docs/SIR_CONNECTOME_PRIOR_ART_2026-12-05.md` the full assessment. **C-28 is the only register entry that rests on external work, and it is a corroboration of C-3's structure, not a new claim and not a reclassification of C-3.** C-14 remains class 6; the addendum records the question it does not answer (rule property or substrate property) and does not discharge it.

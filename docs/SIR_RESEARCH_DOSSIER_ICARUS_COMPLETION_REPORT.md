# SIR Research Dossier — Project Icarus: Completion Report

**WP2 deliverable** — read-only research, documentation and evidence collection.  
**Repository:** `fly-cognition` @ `8a757c7` (clean tree; `main` == `origin/main`).

## Deliverables produced

| # | Deliverable | Path | Status |
|---|---|---|---|
| 1 | Technical research dossier | `docs/SIR_RESEARCH_DOSSIER_ICARUS.md` | Written |
| 2 | Evidence register (itemized claim inventory, 6 classifications) | `docs/SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` | Written |
| 3 | Completion report (this document) | `docs/SIR_RESEARCH_DOSSIER_ICARUS_COMPLETION_REPORT.md` | Written |

## Scope honored (WP2 §6 restrictions)

- **No source code modified** — `git diff 8a757c7..HEAD -- fly/` is empty; all changes are confined to `docs/`.
- **No experiments executed** — all results cited from existing tracked verdict JSONs and `results/ica_m1/` (ICA-M1-1, already committed).
- **No learning parameters changed** — `RETRIEVAL_HZ = 41.5`, plasticity `eta=1e-4`/`w_max=766`, guard 150,000 spikes/trial all frozen (bit-pinned in `fly/api.py`, `fly/plasticity.py`).
- **No validated experimental artefacts modified** — existing `results/*` verdict JSONs untouched.
- **Historical n=8 report not promoted** — classified as historical evidence only (raw JSONs unrecoverable; authorization unresolved); Hybrid Stage 2 verdict unchanged.
- **Original n=1 and independently verifiable evidence preserved** — ICA-M1-1 n=1 association (`results/ica_m1/association.json`), Phase B separability, and all Phase 4–7 verdicts intact.
- **Stage 3 v2 execution directory not inspected** — per restriction.
- **No outcomes assumed from pending experiments** — all claims trace to executed, tracked results only.
- **No claims about overall SiR intelligence** — dossier explicitly states Icarus is a specialized substrate, not an intelligent system.

## Major findings (from the evidence register)

**Demonstrated (class 1):** bounded associative learning with located retention and selective erasure (P2 8/8, P3 16/16, P4b 4/4, L6a 11/11); closed-loop conditioning (E1 PASS 4/4); location-cue separability measured (SEPARABLE; pairwise cosine/Jaccard 0.0); n=1 location association acquired and retrieved (25 edges, 84.0 Hz vs 41.5 Hz threshold; wrong-cue 0.0; hash-stable across 5 blanks); dopamine broadcast refuted; reversal learning negative (potentiative-only weights); held-out learnability predictor negative (4/6).

**Not demonstrated (class 5):** general reasoning, multi-hop reasoning, autonomous planning, general goal management, general episodic memory, complete full-simulation-state recovery.

**Implemented but scope-limited (class 2):** versioned API v1.1.0 with checkpointing; n=8 corrected protocol validated (44/44 tests, 12/12 checks) but never executed as evidence.

**Negative/recorded (class 6):** reversal failure, full-drive guard firing (Stage 1 blocker).

## Limitations preserved

- Single MN9_L readout — location identity carried by cue/association id (caller-side), not by the readout channel.
- Narrow characterized acquisition regime (GNG521-class); transfer weak; reversal negative.
- Location acquisition evidence is n=1 exploratory; n=8 replication exists only as a frozen protocol plus an unrecoverable historical report with unresolved authorization.
- Trial-boundary checkpoint restore supported; full mid-simulation recovery untested.

## Unresolved research questions

1. **n=8 replication evidence** — corrected protocol frozen (hash `54e380d91bcd376a…`) on branch `recovery/wp4-g1` @ `21e7686`; raw JSONs unrecoverable locally; execution authorization unresolved; rerun prohibited without explicit authorization.
2. **Full-simulation-state recovery** — segmented-vs-continuous equivalence untested (Open Decision OD-1 in Hybrid spec).
3. **Broader acquisition regimes** — held-out predictor failed; learnability measured but not predictable beyond GNG521-class cues.
4. **ALS–Icarus integration at M1** — coordinator-mediated channel assumed (OD-3); direct bidirectional channel unproven pending E4.

## Verification state

- `fly/` untouched: `git diff 8a757c7..HEAD -- fly/` = 0 lines.
- Existing test suite previously green at baseline (206/206 then 181/181); this commit adds documentation only.
- Claim-audit discipline: 50 doc checks + 18 inventory claims @ 0 failures (per `docs/TECHNICAL_REPORT.md`).
- All evidence classifications traceable to source files, artefacts, commit hashes and test counts in the evidence register.

## Branch state

- `main` → `8a757c7` (unchanged, matches `origin/main`)
- `recovery/wp4-g1` → `21e7686` (recovered WP4-G1 work + this dossier committed on top)
- Bundle backup verified: `C:/Users/user/backups/fly-cognition-recovery-wp4g1-21e7686.bundle`

## Recommendation

The dossier is complete at the documentation level. No further WP2 implementation is required. The next gate on the SiR M1 roadmap is **authorization to execute the Stage-3 real-substrate matrix** (Hybrid side), which remains gated and must not proceed without it.

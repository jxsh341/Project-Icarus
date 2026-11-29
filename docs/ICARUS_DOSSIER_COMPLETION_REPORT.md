# ICARUS DOSSIER — Completion Report

**Assignment:** Comprehensive Icarus technical dossier (documentation-only). **Baseline:** `main` @ `8a757c7`; this commit adds `docs/` files only — `git diff 8a757c7..HEAD -- fly/` is empty; no simulations executed; no parameters, configs, artefacts, or historical results modified; SiR-AE not touched.

## Documents created

1. `docs/ICARUS_TECHNICAL_DOSSIER.md` — architecture, biological foundations, computation/learning, capabilities/evidence, maturity, SiR relationship.
2. `docs/ICARUS_LIMITATIONS_AND_FUNDING_ROADMAP.md` — computational/architecture/learning/experimental limitations (verified present), funding-addressable opportunities E1–E5 with risks and predictability, short/medium/long roadmap, evidence-register summary.
3. This report.
(Companion from prior WP2: `docs/SIR_RESEARCH_DOSSIER_ICARUS.md` + `..._EVIDENCE_REGISTER.md` — 27-claim register.)

## Files inspected

`fly/api.py` (v1.1.0, contracts, RETRIEVAL_HZ=41.5), `fly/dynamics/lif.py` (LIF equations, 3 drive channels, stateless per call), `fly/plasticity.py` (V_CLIP, eta=1e-4, w_max=766, guard 150k), `fly/training.py`, `fly/embodiment/`, `tests/` (206 collected), `docs/TECHNICAL_REPORT.md`, `docs/ICARUS_COGNITIVE_READINESS.md`, verdict JSONs under `results/` (P1–P5, L6a/L6b, E1, ICA-M1-1), `data/processed/neuprint_snapshots/run-007/metadata.json`, Hybrid `SIR program` docs (Stage 2 verdict B, OD-1..OD-10).

## Relevant commits

`8a757c7` (ICA-M1-1 complete, baseline), `135a8d6` (WP2 dossier), `f8cc504` (206/206 tests), `02991f2` (181/181 close-out), `64c1aa3` (embodiment), `d638b1b` (API v1.0.0), `3575564`/`69da62d`/`3ac98a8`/`9806427` (E1/P3/P4b/L6a verdicts), recovered WP4-G1 on `recovery/wp4-g1` @ `21e7686` (bundle backup verified).

## Relevant experimental evidence (all pre-existing, tracked)

P2 PASS 8/8; P3 PASS 16/16; P4b PASS 4/4; L6a 11/11 (oracle 44/44, LOO 1.000); E1 PASS 4/4; ICA-M1-1 Phase B SEPARABLE (cosine/Jaccard 0.0) + Phase C DEMONSTRATED n=1 (25 edges, 84.0 Hz vs 41.5, wrong-cue 0.0, hash-stable 5 blanks); P1 NEGATIVE-ACQUISITION; reversal NEGATIVE; full-drive guard firing 163,356>150,000 (recorded blocker).

## Confirmed limitations (verified in current code)

CPU-only (no GPU path); ~90 s/trial wall time; per-call stateless simulation (no cross-step membrane/RNG state); exactly 3 independent drive channels; API slot overwrite behaviour; trial-level dict output; single MN9_L readout; potentiative-only plasticity (reversal negative); narrow acquisition regime; retention tested only to ~30 trials/25 cycles; n=8 replication evidence unrecoverable (historical report only, authorization unresolved).

## Unresolved scientific questions

1. n=8 replication — protocol frozen, raw JSONs lost, authorization unresolved; no rerun without explicit authorization.
2. Segmented-vs-continuous simulation equivalence (OD-1) — untested.
3. Reversal learning — negative under current rule; may be structural (coincidence waste ~300 Hz).
4. Learnability beyond GNG521-class cues — predictor failed 4/6.
5. Direct ALS↔Icarus channel (OD-3) — pending E4.

## Potential funding priorities (from roadmap doc)

E1 GPU simulation infrastructure (predictable engineering, does not fix architecture limits) > E2 high-rate instrumentation > E5 independent validation (addresses the n=8 artefact gap) > E3 larger authorized experiments > E4 staff (reversal/temporal learning = exploratory science). Non-fundable open questions (reasoning, planning, episodic memory, mid-sim recovery) are research, not compute.

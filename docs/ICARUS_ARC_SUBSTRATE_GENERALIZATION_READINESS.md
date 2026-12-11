# ICARUS-ARC — Substrate-Generalization Readiness (NO SECOND SUBSTRATE EXISTS — execution blocked, not deferred)

**Purpose:** respond to the reviewer's substrate-generalization priority with evidence about what data actually exists, and preregister the acceptance criteria any future second substrate must meet. No replication execution is proposed now because **no independent second substrate is available**.

## 1. Candidate audit (2026-12-11)

| Candidate | Finding | Independence verdict |
|---|---|---|
| run-006 | `male-cns:v0.9`, same neuPrint server as run-007; 47,889 nodes, **28,062 shared with run-007 (58.6 % of run-006)**; MN9_L (10331) present in both | **NOT independent** — same specimen, same reconstruction version, majority-overlapping cell populations |
| run-001…run-005 | Same `male-cns` lineage of extractions (earlier/smaller subgraphs) | NOT independent for the same reason |

**Consequence:** using run-006 (or any earlier run) as a "second substrate" would manufacture a false generalization claim. The overlap is measured, not assumed. Substrate generalization therefore remains **untestable with local data**, exactly as the readout-generalization requirement remained after MN9_R's rejection.

## 2. Preregistered acceptance criteria for a future second substrate (S1–S5)

Any future substrate-generalization study may only be preregistered after a candidate passes ALL of:

- **S1 specimen independence:** a different animal/specimen reconstruction (e.g., a different neuPrint dataset such as female MANC, hemibrain, or another VNC reconstruction), OR an explicitly justified non-overlapping cell population with the same-specimen limitation stated as a permanent qualification ("regional generalization", never "substrate generalization").
- **S2 measured overlap:** body-id overlap with run-007 must be measured and reported; >5 % shared neurons disqualifies the candidate from unqualified substrate-generalization claims.
- **S3 functional validation:** the candidate must pass its own acquisition/retrieval validation (silent innate baselines, acquisition-sensitive readout, determinism) before any replication measurement — the same discipline as the MN9_R V-gates.
- **S4 readout validation on the new substrate:** a validated readout on THAT substrate (MN9_L's presence in run-006 would not transfer validation; readout validation is per-substrate).
- **S5 separate preregistration:** the replication protocol (acquisition, dose-response, boundary, verdict definitions) must be frozen and separately authorized with its own digest, reusing the existing verdict definitions verbatim so results are comparable.

## 3. What remains true now

- ICARUS-ARC-01's consolidation and cue-dependent retrieval effects are demonstrated **on run-007 through MN9_L only**.
- Weight-level protection is cue-uniform; retrieval-level persistence is cue-dependent; deprotected erasure abolishes retrieval; erase semantics are distinct operations — all within that single validated configuration.
- Readout generalization: NOT established (MN9_R rejected at V3). Substrate generalization: NOT tested (no independent substrate exists locally). Both are open requirements with explicit acceptance gates, not silently dropped.

## 4. Status

Restricted I2 activation remains ACTIVE within its validated envelope. No execution is authorized or proposed by this document. Any future candidate substrate requires S1–S5 adjudication before a replication preregistration is written.

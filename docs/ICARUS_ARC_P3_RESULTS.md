# ICARUS-ARC P3 — Per-Neuron-Rate Telemetry Results (EXECUTED vs digest decea6d4, single pass)

Single authorized pass, 8/8 runs (4 calibration + 4 validation, frozen `Random(20261218)` seeds), readout 648…825924 configuration only. **Zero E-class incidents; all 8 runs passed every exact-equality replay comparator (quarantine = False everywhere); state-hash guards green in all snapshots; run-007 hash `384406e9` and pristine hash verified per run; K, graph, rule, regime untouched.** Two L0 launch failures (missing log directory; a script cleanup bug) occurred pre-record — no telemetry data existed, nothing was quarantined or replaced; both attempts and the fix are preserved (`abc63d4`, `6525f6a`).

## Frozen sequence honoured

Activation requirement recorded before telemetry (ḡ_act = 4.4 mV, Λ_act = 3200 weight·Hz, single-kick threshold empirically ≈162; manifest annex at `5f3c442`). Calibration axes determined and frozen **before** validation was examined; validation then read as replication.

## Frozen calibration determinations

| Axis | Determination | Per-seed evidence |
|---|---|---|
| **1 — H2 recruitment (j\* alone)** | **H2 CONFIRMED** | j\* = 648…496387157 SILENT (0.0 Hz) at P2 in **all 4 calibration runs** — and at P1 too |
| **2 — Total delivery (all J)** | **DELIVERY-ZERO** | D̂_R = 0 in all 4: **no J intermediate fired at P2 in any run** (all three 0.0 Hz at both probes) |
| **3 — H1 (drive vs ḡ_act)** | **INDETERMINATE** | No delivered drive exists to compare against the frozen activation requirement |

Joint reading: the (CONFIRMED, ZERO) cell — the classic overlap bottleneck. Under the reproduced V3-failing conditions, **none of the three readout-feeding intermediates was ever recruited**: the 23–25 firing 1-hop targets and the readout-feeding set J are **disjoint**. The strongest intermediate j\* was not merely under-driven — it never appeared in the firing population at all.

## Validation replication

All 4 validation runs: j\* silent, all J silent, delivery zero, 100–105/373 edges engaged, every comparator passed, quarantine False. **Replication CONFIRMS the frozen calibration determination with zero disagreement** (H2 CONFIRMED, 8/8 runs across both splits).

## H3 — not applicable on the measured composition

Replayed-engaged edges (94–100/373 per calibration run — potentiation demonstrably occurred under the ARC-03B seeds) **exclude all three J intermediates**: engaged-targets ∩ J = ∅ in every run, and Δr(J) = 0 everywhere. With no engaged intermediate, the §5 H3 rule has no admissible subject: **H3 is vacuous on this composition** (reported as such, not adjudicated). Notably, P1's engagement under its own seed space DID reach all three route intermediates — a seed-space difference recorded in each layer's own terms and never pooled.

## What this establishes (bounded per §0/§9)

**Layer i (direct, reproduced conditions):** under the exact ARC-03B Stage F conditions, the strongest downstream intermediate j\* — and both weaker intermediates — never fired at any probe, in any of 8 runs across two disjoint seed groups; total delivered drive to the readout via the measured routes was **zero**; potentiation under these seeds never touched the expression routes. **The FANC expression bottleneck is recruitment (H2), not drive magnitude (H1 unassessable at zero drive).** This resolves the P2 ranking: H2 confirmed as the operative bottleneck for the measured routes; H1 remains a true structural property of the frozen graph (P2) but was never exercised because no intermediate fired.

**Layer ii (conditional inference-to-history):** the original ARC-03B executions did not record per-neuron rates. All aggregate comparators passed, which supports — but does not prove at trajectory level — that the historical runs behaved identically. Any statement that j\* "did not fire during the original ARC-03B executions" is a conditional inference under §0, not a recorded historical fact.

**Cannot be claimed:** readout expression, memory, retrieval, adaptation, cognition; a proven complete causal account (H1's structural deficit coexists with H2's recruitment failure — both documented, on separate axes); generalization beyond the measured routes/regime. Positive downstream drive was never observed, so no expression question arises. ARC-03B's terminal result and all historical failures remain immutable; no FANC qualification attempt is made or implied.

## Programme position after P3

L1 structural ✓ → L2 transmission ✓ (24–25 1-hop targets fire) → L3 engagement ✓ (P1, own seed space) → **L4 blocked at RECRUITMENT: the cue-activated population and the readout-feeding intermediates are disjoint under the measured conditions** → L5 unreached. Per the frozen protocol P3 is terminal in one pass; any next step requires its own preregistration, review, and separate execution authorization.

Per-run records: `results/ica_arc/arc03/p3_telemetry/` (analysis logs in `p3_telemetry_retry1/` — log directory only).

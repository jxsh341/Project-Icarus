# ARC-WP01 / Workstream E — Commercial Opportunity Assessment

**Claim categories:** Demonstrated by existing evidence / Untested hypothesis — labelled per item. Novelty is argued only from the specific computational implementation and measured results, never from biological inspiration.

## 1. The defensible technical core

ARC's differentiated asset is not "biologically inspired learning" — it is a **deterministic, erasable, certifiable memory layer** with these measured properties:

| # | Capability | Status | The measured artifact |
|---|---|---|---|
| 1 | **Bit-exact retention as a dynamical fixed point** | Demonstrated | learned weights bit-identical through 12 no-input blocks, weight-hash-verified |
| 2 | **Synapse-level erasure with certification** | Demonstrated | rank-targeted decay floors 25/25 + 9/9 carriers in 8/8 reps; membership-oracle forgetting 11/11, ablation-stable |
| 3 | **Controlled-forgetting dose-response with measured boundaries** | Demonstrated | a\* = 0.6 (GNG521), 0.4 (GNG491), > 0.6 (GNG380); graded τ-sweep matches analytic prediction 16/16 |
| 4 | **Located failure attribution** | Demonstrated | every negative (extinction, decay, broadcast DA, MN9_R, run-006, ARC-03/03B) has a measured cause — no unexplained failures in the record |
| 5 | **Closed-loop acquisition on an embodied scaffold** | Demonstrated (E1, 4/4 + 4 pristine controls) | loop closes autonomously; footprint = the same 25 edges as open-loop |
| 6 | **Multi-memory protection** | Demonstrated for *protection/erasure* (disjoint edges bit-unchanged, zero collateral) | P4 |
| 7 | **Multi-memory simultaneous acquisition** | **Hypothesis (fragile)** | P4 combined acquisition 1–2/4 — the known gap replay (Workstream C) targets |
| 8 | **Cross-substrate transfer** | **Hypothesis (blocked at recruitment)** | FANC structurally qualified; recruitment bottleneck measured (P2/P3) |
| 9 | **Learning capacity after repeated acquire/erase cycles** | **Untested** | no experiment has cycled acquisition→erasure→acquisition |

## 2. Differentiators against conventional continual learning

- **vs replay buffers:** after consolidation, the weights *are* the memory — bit-identical without stored data; erasure removes the need to "unlearn" in data. Replay buffers must retain samples forever and cannot certify forgetting.
- **vs regularization (EWC/SI/MAS):** no importance-weighting machinery, no task-vector bookkeeping; forgetting is a physical, targeted, verifiable operation on an explicit footprint — with a measured dose-response and a membership oracle that certifies the erasure.
- **vs neuro-plausible learning rules in spurious simulators:** every claim traces to a hash-pinned substrate with per-trial checkpoints; every negative is located. The **methodology itself** (frozen digests, quarantine rules, axis-decoupled decision tables, integrity determinations) is a trust artifact for any partner evaluating the evidence.
- **vs neuromorphic deployments:** the mechanism is local, gradient-free, deterministic, and bounded by a hard recruitment guard — a natural fit for on-device continual learning where uncontrolled weight drift is the blocker.

## 3. Application theses (strongest first)

1. **Safety-critical memory editing:** systems that must *provably forget* (privacy-regulated learned state, revocable behaviors). The erasure + membership-oracle pair is the pitch: "delete this association, here is the certificate it is gone." — *demonstrated in vitro on the substrate.*
2. **Continual-learning substrate for robotics/agents:** persistent adaptation with interference-resistant protection and selective removal, on neuromorphic or spiking-class hardware. — *mechanism demonstrated; scaling untested.*
3. **Hybrid architectures:** ARC as a certified-memory co-processor alongside conventional learners (the conventional net proposes, ARC consolidates/protects/erases). — *proposed architecture.*
4. **Experimental-platform licensing:** the preregistration/adjudication harness as a method for trustworthy autonomous-research claims. — *demonstrated internally.*

## 4. IP opportunities (defensible, implementation-specific)

- Rank-targeted, drive-independent floor-erasure **with membership-oracle certification** (the pair, not either alone).
- Cue-specific erase-boundary measurement + prediction (the GNG380 boundary was *predicted* from the mechanism before measurement — a predictive, not descriptive, claim).
- Pre-registration/integrity harness for autonomous experimental agents (incident classes, replay-quarantine, axis decoupling, reachability analysis).
- Recruitment-overlap diagnosis pipeline (per-neuron telemetry + frozen-code activation-requirement scan) for substrate portability assessment.

## 5. Minimum convincing demonstration for partners

**"Two memories, one erasure, full re-learning":** acquire A and B (via the Workstream-C interleaved-replay design, turning P4's fragile 1–2/4 into ≥ 3/4); erase A by rank-targeted decay with floor + membership-oracle certification; show B bit-identical; then re-learn a new association C on the same substrate — demonstrating capacity retention after the full cycle (capability #9, currently untested — this demo would close it). Every step hash-verified and preregistered. This single demo exercises claims 1, 2, 3, 6 and closes 7 and 9.

## 6. Honest limitations to state to any partner

Single substrate family and task domain so far; readout transfer across substrates is blocked at recruitment (measured, not speculative); n is small per experiment (4–8 reps); the substrate is 40 k neurons — scale beyond it is untested. ARC 2.0's credibility strategy is to keep the located-failure discipline: claim exactly what the certificates say.

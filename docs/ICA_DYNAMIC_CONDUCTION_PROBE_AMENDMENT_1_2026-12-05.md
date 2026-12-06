# AMENDMENT 1 — The Icarus Dynamic Conduction Probe (IDCP)

**Amended:** 2026-12-05
**Amends:** `docs/ICA_DYNAMIC_CONDUCTION_PROBE_PREREG_2026-12-05.md` (sha256 `46a9a9f6ce76173f…`, committed before any trial ran)
**Status:** **THE ORIGINAL PREREGISTRATION STANDS AS WRITTEN AND IS NOT EDITED. THIS IS A SEPARATE, DATED DOCUMENT, AND THE ARTEFACT RECORDS BOTH SHA256s AND THIS REASON.**

## Why the amendment was necessary

**The preregistered drive drove this substrate epileptiform, and the probe's first run did not complete.**

The measured facts, from the first run's own process:

- **The trial's spike count exceeded the substrate's registered stability limit.** The substrate's own registered `max_spikes_per_trial` is **150,000**, and its own threshold note records the signed-run maximum as *"37,560 on run-007 at (200,200) driven"* — that is, **a 36-GRN drive in the substrate's characterised regime.** The preregistered drive — **a whole region at 40 Hz** — puts the closure far outside that regime.
- **The process's resident memory peaked at 8.48 GiB** on a host with 15.71 GiB, and oscillated between 0.37 and 8.48 GiB across the run. **The memory is the cost of RECORDING the spike storm**: `simulate_lif` returns `spike_times`, a per-neuron list of spike times, and at the preregistered drive the closure emits spikes without bound.
- **The run did not finish**, and it was stopped.

**This is also, almost certainly, the cause of the combined-tree proof's C2 deaths.** The proof died in C2 in three separate runs, with no Python traceback, no Windows application error and no resource-exhaustion event, while C0 and C1 passed in every run. **A process that vanishes without a traceback was killed, and the memory peak is the mechanism the probe reproduced.** (The probe was run alongside the proof at the time of one of those deaths — **which was a mistake on my part, and it is recorded here rather than hidden.**)

## The amendment

| | preregistered | amended | why |
|---|---|---|---|
| **the trial duration** | 1000 ms | **200 ms** | **the spike count scales with the duration, so this is the parameter that brings the trial back inside the substrate's registered regime.** 200 ms is the substrate's own characterised window — its retrieval measurement found 180 ms the first duration above the retrieval threshold — and it is 10 membrane time constants (τ = 20 ms), so a relay chain has time to fire |
| the drive | a whole region at 40 Hz | **unchanged** | the published rate, and the published comparison is the point |
| the response threshold | 0.2 Hz | **unchanged** | **it is a RATE, and a rate does not scale with the duration.** The 0.2 Hz threshold is therefore the same threshold on a shorter trial |
| the control threshold | 3 × the baseline's SD | **unchanged** | and it is **vacuous on this substrate anyway**, because the substrate's baseline is exactly zero — its registered thresholds record that the spontaneous rate is 0 spikes across 30 trials. The artefact says so |
| the pathway-null | the same drive with the driven region's outgoing weights zeroed | **unchanged** | it is the criterion that carries the map here, and it comes from the substrate's own `silenced` mechanism |
| the stability cap | 150,000 spikes per trial | **unchanged, BUT NOW ENFORCED AS A HARD ABORT** | **see below** |

## The hard abort

**If any trial's spike count exceeds the registered 150,000, THE PROBE STOPS IMMEDIATELY AND REPORTS THE REGION THAT DID IT.** It does not continue to the next region.

**A partial map with the offending region named is a result. A run that is killed is not.** And the abort is the thing that makes the probe safe to run on a substrate whose stability is characterised only for a narrow drive.

## What is NOT amended

- **The regions, the partition, the seeds, the readout, the three criteria, the decision rule and the null result's standing** are all exactly as preregistered.
- **The degree- and sign-preserving rewire twin remains excluded**, for the reason given in the preregistration.
- **No plasticity is armed, no scope is consumed, the substrate is not modified, and the probe decides nothing.**

## The artefact's bindings, extended

The artefact now records **the preregistration's sha256, this amendment's sha256, the script's sha256, the matrix's sha256 and the region assignment's sha256** — and the reason for the amendment, in full.

**So a reader can see exactly what was changed, when, and why — which is the whole point of an amendment.**

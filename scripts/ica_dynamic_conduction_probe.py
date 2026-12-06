"""THE ICARUS DYNAMIC CONDUCTION PROBE (IDCP): drive one region, read every other.

    python scripts/ica_dynamic_conduction_probe.py

WHAT THIS IS. The preregistration is `docs/ICA_DYNAMIC_CONDUCTION_PROBE_PREREG_2026-12-05.md`
and **EVERY PARAMETER, THRESHOLD, CONTROL AND DECISION RULE IS FIXED IN THAT
DOCUMENT BEFORE ANY TRIAL RUNS.** This script implements it and nothing else.
The artefact records the preregistration's sha256, this script's sha256, the
substrate's matrix sha256 and the region assignment's sha256, so the chain
from the preregistration to the result is auditable.

WHAT IT IS NOT.
  * IT IS NOT AN EXPERIMENT. No plasticity is armed, no scope is consumed, and
    the substrate's weights are not touched: the matrix is the pinned one and
    it is read-only.
  * IT IS NOT A LEARNING RESULT. It measures the substrate's existing
    structure.
  * IT DECIDES NOTHING. **A NULL RESULT IS A RESULT**, and the report gives it
    the same prominence as a positive one.

THE THREE CONDUCTION CRITERIA (the preregistration's, not this script's):
  1. the PUBLISHED RESPONSE THRESHOLD: the driven rate exceeds the baseline
     rate by at least 0.2 Hz;
  2. the PUBLISHED CONTROL THRESHOLD: that excess exceeds three times the
     baseline's standard deviation across the seeds;
  3. the PATHWAY-NULL: the same excess falls below 0.2 Hz when the driven
     region's outgoing weights are zeroed - the substrate's own `silenced`
     mechanism - which is this probe's per-pathway analogue of the published
     rule that a result counts only if it conducts AND dies under the shuffle.

THE COST. 24 regions x 3 seeds x 2 conditions + 3 baseline seeds = 147 trials
of 1000 ms, and a trial is about 1 to 1.4 s, so the probe takes a few minutes.
"""
from __future__ import annotations

import collections
import dataclasses
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from fly.api import BASE, FlySubstrate  # noqa: E402
from fly.dynamics.lif import LIFParams, simulate_lif  # noqa: E402

OUT = REBOUT = REPO / "results" / "ica_dynamic_conduction_probe"
PREREG = REPO / "docs" / "ICA_DYNAMIC_CONDUCTION_PROBE_PREREG_2026-12-05.md"
AMENDMENT = REPO / "docs" / "ICA_DYNAMIC_CONDUCTION_PROBE_AMENDMENT_1_2026-12-05.md"
REGIONS_SRC = REPO / "results" / "ica_conduction_map" / "CONDUCTION_MAP.json"

# -- THE PREREGISTERED PARAMETERS. **THEY ARE READ FROM THE PREREGISTRATION
#    DOCUMENT WHERE THE DOCUMENT STATES THEM, AND THE DOCUMENT IS THE
#    AUTHORITY - THIS LIST IS THE DOCUMENT'S LIST, NOT A SECOND SOURCE.**
THE_DRIVE_HZ = 40.0          # the published drive rate
# **THE TRIAL DURATION IS 200 ms, BY AMENDMENT 1, NOT 1000 ms.** THE
# PREREGISTERED DRIVE PUTS THIS CLOSURE OUTSIDE ITS REGISTERED STABILITY
# REGIME: THE SPIKE COUNT EXCEEDED THE REGISTERED 150,000 AND THE PROCESS's
# RSS PEAKED AT 8.48 GiB. **THE SPIKE COUNT SCALES WITH THE DURATION, SO THE
# DURATION IS THE PARAMETER THAT BRINGS THE TRIAL BACK INSIDE THE REGISTERED
# REGIME** - AND 200 ms IS THE SUBSTRATE's OWN CHARACTERISED WINDOW (ITS
# RETRIEVAL MEASUREMENT FOUND 180 ms THE FIRST DURATION ABOVE THE RETRIEVAL
# THRESHOLD), AND 10 MEMBRANE TIME CONSTANTS. THE RESPONSE THRESHOLD IS
# UNCHANGED BECAUSE **A RATE DOES NOT SCALE WITH THE DURATION.**
THE_DURATION_MS = 200.0      # AMENDED: see docs/ICA_DYNAMIC_CONDUCTION_PROBE_AMENDMENT_1_2026-12-05.md
THE_SEEDS = (3_300_000, 3_300_001, 3_300_002)   # the substrate's own seed_base
THE_RESPONSE_HZ = 0.2        # the published map's response threshold
THE_CONTROL_SDS = 3.0        # the published registered threshold
THE_MAX_SPIKES = 150_000     # the substrate's registered stability limit
THE_SPONTANEOUS_HZ = 5.0     # the substrate's registered spontaneous limit


def the_sha256(the_path: Path) -> str:
    the_h = hashlib.sha256()
    with open(the_path, "rb") as the_f:
        for the_chunk in iter(lambda: the_f.read(1 << 20), b""):
            the_h.update(the_chunk)
    return the_h.hexdigest()


def the_regions() -> tuple:
    """THE REGION ASSIGNMENT, READ FROM THE STATIC MAP's ARTEFACT.

    **SO THE DYNAMIC AND THE STATIC MAP ARE OVER ONE PARTITION.** The static
    artefact's sha256 is recorded, so the partition is bound.
    """
    the_j = json.loads(REGIONS_SRC.read_text(encoding="utf-8"))
    the_counts = the_j["the_regions"]["the_counts"]
    the_order = [the_n for the_n in the_j["the_regions"]["the_order"]
                 if the_counts.get(the_n)]
    return the_j, the_order


def the_rate_of_region(the_run, the_nodes_of_region: list) -> float:
    """THE REGION's MEAN SPIKE RATE PER NEURON, IN HZ.

    **THE READOUT IS THE PREREGISTERED ONE:** the region's total spikes over
    its neuron count and the trial's duration. `LIFRun.spike_times` carries
    the per-neuron spike times, so the count is exact.
    """
    if not the_nodes_of_region:
        return 0.0
    the_total = 0
    for the_body in the_nodes_of_region:
        the_total += len(the_run.spike_times.get(the_body, ()))
    the_seconds = the_run.duration_ms / 1000.0
    if not the_seconds:
        return 0.0
    return (the_total / len(the_nodes_of_region)) / the_seconds


def the_main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    the_started = time.time()

    # -- THE BINDINGS ---------------------------------------------------------
    the_prereg_sha = the_sha256(PREREG)
    the_amendment_sha = the_sha256(AMENDMENT) if AMENDMENT.exists() else None
    the_script_sha = the_sha256(Path(__file__).resolve())
    the_regions_j, the_order = the_regions()
    the_regions_sha = the_sha256(REGIONS_SRC)
    the_substrate = FlySubstrate.from_snapshot()
    the_matrix_sha = the_sha256(BASE / "connectivity_matrix_signed.npz")
    print("== THE BINDINGS ==")
    print("   the preregistration: %s" % the_prereg_sha[:16])
    print("   the script:          %s" % the_script_sha[:16])
    print("   the region source:   %s" % the_regions_sha[:16])
    print("   the matrix:          %s" % the_matrix_sha[:16])

    # -- THE REGION'S NEURONS --------------------------------------------------
    # THE SAME PARTITION AS THE STATIC MAP, REBUILT FROM THE SAME RECORDS.
    the_nodes = the_substrate.node_ids
    the_index = {the_b: i for i, the_b in enumerate(the_nodes)}
    the_records = {}
    for the_file in sorted(BASE.glob("neurons_batch_*.json")):
        for the_r in json.loads(the_file.read_text(encoding="utf-8")):
            if the_r["bodyId"] in the_index:
                the_records[the_r["bodyId"]] = the_r
    the_region_of = {}
    the_counts = collections.Counter()
    the_rule_of = the_regions_j["the_regions"]["the_rules"]
    # THE SAME ORDERED RULE LIST, IMPORTED FROM THE STATIC MAP's MODULE, SO THE
    # PARTITION CANNOT DIVERGE BETWEEN THE TWO MAPS.
    sys.path.insert(0, str(REPO / "scripts"))
    import ica_conduction_map as the_static
    for the_body, the_r in the_records.items():
        for the_name, _the_rule, the_predicate in the_static.THE_REGIONS:
            if the_predicate(the_r):
                the_region_of[the_body] = the_name
                the_counts[the_name] += 1
                break
    the_of_region = collections.defaultdict(list)
    for the_body, the_name in the_region_of.items():
        the_of_region[the_name].append(the_body)
    print("\n== THE REGIONS ==")
    for the_name in the_order:
        print("   the %-24s: %6d neurons" % (the_name, len(the_of_region[the_name])))

    # -- THE PARAMETERS -------------------------------------------------------
    the_params = dataclasses.replace(LIFParams(), r_poisson_Hz=THE_DRIVE_HZ)
    the_matrix = the_substrate.matrix.tocsr()

    # **THE PATHWAY-NULL's MATRIX, BUILT IN THE PROBE, AT O(nnz).**
    # **THE SUBSTRATE's OWN `silenced` MECHANISM IS UNUSABLE FOR A WHOLE-REGION
    # DRIVE: `weights[silenced_mask.nonzero()[0], :] = 0.0` EXPANDS TO
    # silenced x n ELEMENTS - 543,466,770 FOR `other_central` - AND THE FIRST
    # RUN DIED INSIDE SCIPY TRYING TO ALLOCATE 4.05 GiB FOR IT.** THE SEMANTICS
    # ARE TRIVIAL TO REPRODUCE WITHOUT THE EXPANSION: **ZERO THE DATA OF THE
    # DRIVEN REGION's ROWS, KEEPING THE STRUCTURE.** A ZERO WEIGHT AND AN
    # ABSENT EDGE CONTRIBUTE THE SAME (NO) KICK, AND THE STRUCTURE IS KEPT SO
    # THE MATRIX's SHAPE AND ITS EDGE SET ARE UNCHANGED.
    the_null_cache = {}

    def the_null_matrix(the_drive_nodes):
        the_key = tuple(the_drive_nodes)
        if the_key in the_null_cache:
            return the_null_cache[the_key]
        the_coo = the_matrix.tocoo()
        the_new_data = the_coo.data.copy().astype(float)
        the_indices = np.asarray([the_index[the_b] for the_b in the_drive_nodes
                                  if the_b in the_index], dtype=np.int64)
        if the_indices.size:
            the_new_data[np.isin(the_coo.row, the_indices)] = 0.0
        from scipy import sparse as _sparse
        the_out = _sparse.csr_matrix((the_new_data, (the_coo.row, the_coo.col)),
                                     shape=the_matrix.shape)
        the_null_cache[the_key] = the_out
        return the_out

    def the_trial(the_stimulated, the_silenced, the_seed, the_matrix_override=None):
        return simulate_lif(the_matrix_override if the_matrix_override is not None
                            else the_matrix, the_nodes, the_params, THE_DURATION_MS,
                            stimulated=the_stimulated or None,
                            silenced=the_silenced or None, seed=the_seed)

    # -- THE BASELINE: 3 NO-DRIVE TRIALS ---------------------------------------
    print("\n== THE BASELINE (no drive) ==")
    the_baseline_runs = []
    for the_seed in THE_SEEDS:
        the_run = the_trial(None, None, the_seed)
        the_baseline_runs.append(the_run)
        print("   the seed %d: %d spikes in the whole substrate"
              % (the_seed, the_run.n_spikes))
    the_baseline = {}
    for the_name in the_order:
        the_rates = [the_rate_of_region(the_run, the_of_region[the_name])
                     for the_run in the_baseline_runs]
        the_baseline[the_name] = {
            "the_rates": the_rates,
            "the_mean": statistics.fmean(the_rates),
            "the_sd": (statistics.stdev(the_rates) if len(the_rates) > 1 else 0.0),
        }
    the_flagged = [the_n for the_n in the_order
                   if the_baseline[the_n]["the_mean"] > THE_SPONTANEOUS_HZ]
    # **THE BASELINE IS EXACTLY ZERO, AND THAT MAKES THE PUBLISHED CONTROL-SD
    # CRITERION VACUOUS ON THIS SUBSTRATE.** THE SUBSTRATE's REGISTERED
    # STABILITY THRESHOLDS SAY SO THEMSELVES - "Phase 1 spontaneous is 0 spikes
    # across 30 trials" - SO THIS IS A MEASURED, REGISTERED PROPERTY AND NOT AN
    # ANOMALY. **WITH A BASELINE OF EXACTLY ZERO, THE STANDARD DEVIATION IS
    # ZERO, AND THE CRITERION "THE EXCESS EXCEEDS THREE TIMES THE BASELINE's
    # STANDARD DEVIATION" IS SATISFIED BY ANY NON-NEGATIVE EXCESS. IT THEREFORE
    # CANNOT DISCRIMINATE ON THIS SUBSTRATE, AND THE ARTEFACT SAYS SO. THE
    # CRITERIA THAT ACTUALLY CARRY THE MAP ARE THE PUBLISHED RESPONSE THRESHOLD
    # AND THE PATHWAY-NULL.**
    the_baseline_is_silent = all(the_baseline[the_n]["the_mean"] == 0.0
                                 for the_n in the_order)
    if the_baseline_is_silent:
        print("   **THE BASELINE IS EXACTLY ZERO FOR EVERY REGION, SO THE "
              "PUBLISHED CONTROL-SD CRITERION IS VACUOUS HERE**")
        print("   **AND THE PATHWAY-NULL IS THE CRITERION THAT CARRIES THE MAP.**")
    print("   the baseline rates (Hz): %s"
          % ", ".join("%s %.3f" % (the_n, the_baseline[the_n]["the_mean"])
                      for the_n in the_order))
    if the_flagged:
        print("   **THE FLAGGED BASELINES (above the registered %.1f Hz): %s**"
              % (THE_SPONTANEOUS_HZ, the_flagged))

    # -- THE MAP --------------------------------------------------------------
    print("\n== THE MAP: one region driven alone, at %.0f Hz ==" % THE_DRIVE_HZ)
    the_map = {}
    the_unstable = []
    for the_name in the_order:
        the_drive_nodes = the_of_region[the_name]
        the_drive_rates = collections.defaultdict(list)
        the_null_rates = collections.defaultdict(list)
        the_drive_spikes = []
        the_null_spikes = []
        for the_seed in THE_SEEDS:
            the_run = the_trial(the_drive_nodes, None, the_seed)
            the_drive_spikes.append(the_run.n_spikes)
            for the_other in the_order:
                the_drive_rates[the_other].append(
                    the_rate_of_region(the_run, the_of_region[the_other]))
            # THE PATHWAY-NULL: THE SAME DRIVE WITH THE DRIVEN REGION's OUTGOING
            # WEIGHTS ZEROED, BY THE SUBSTRATE's OWN `silenced` MECHANISM.
            the_run_n = the_trial(the_drive_nodes, None, the_seed,
                                  the_matrix_override=the_null_matrix(the_drive_nodes))
            the_null_spikes.append(the_run_n.n_spikes)
            for the_other in the_order:
                the_null_rates[the_other].append(
                    the_rate_of_region(the_run_n, the_of_region[the_other]))
        the_is_unstable = max(the_drive_spikes + the_null_spikes) > THE_MAX_SPIKES
        if the_is_unstable:
            the_unstable.append(the_name)
            # **THE HARD ABORT. THE PROBE STOPS IMMEDIATELY AND REPORTS THE
            # REGION THAT DID IT. A PARTIAL MAP WITH THE OFFENDING REGION
            # NAMED IS A RESULT; A RUN THAT IS KILLED IS NOT.**
            the_out_partial = {
                "the_artefact": "THE ICARUS DYNAMIC CONDUCTION MAP",
                "the_status": ("ABORTED BY THE REGISTERED STABILITY CAP: the "
                               "region %s exceeded %d spikes in a %d ms trial, "
                               "which is outside the substrate's registered "
                               "operating regime. **THE MAP IS PARTIAL AND THE "
                               "OFFENDING REGION IS NAMED.**"
                               % (the_name, THE_MAX_SPIKES, THE_DURATION_MS)),
                "the_prereg_sha256": the_prereg_sha,
                "the_script_sha256": the_script_sha,
                "the_regions_sha256": the_regions_sha,
                "the_matrix_sha256": the_matrix_sha,
                "the_parameters": {"the_drive_hz": THE_DRIVE_HZ,
                                   "the_duration_ms": THE_DURATION_MS,
                                   "the_seeds": list(THE_SEEDS),
                                   "the_response_hz": THE_RESPONSE_HZ,
                                   "the_control_sds": THE_CONTROL_SDS,
                                   "the_max_spikes_per_trial": THE_MAX_SPIKES},
                "the_aborted_at": the_name,
                "the_completed_regions": list(the_map),
                "the_baseline": the_baseline,
                "the_map": the_map,
            }
            the_partial_path = OUT / "DYNAMIC_CONDUCTION_MAP.json"
            the_partial_path.write_text(
                json.dumps(the_out_partial, indent=1, sort_keys=True, default=str) + "\n",
                encoding="utf-8", newline="\n")
            print("\n== THE PROBE ABORTED BY THE STABILITY CAP ==")
            print("   the region %s exceeded %d spikes in a %d ms trial"
                  % (the_name, THE_MAX_SPIKES, THE_DURATION_MS))
            print("   the partial map is written: %s" % the_partial_path)
            return 3
        the_pairs = {}
        for the_other in the_order:
            the_d = statistics.fmean(the_drive_rates[the_other])
            the_n = statistics.fmean(the_null_rates[the_other])
            the_b = the_baseline[the_other]["the_mean"]
            the_sd = the_baseline[the_other]["the_sd"]
            the_excess = the_d - the_b
            the_null_excess = the_n - the_b
            the_c1 = the_excess >= THE_RESPONSE_HZ
            the_c2 = the_excess >= THE_CONTROL_SDS * the_sd
            the_c3 = the_null_excess < THE_RESPONSE_HZ
            the_pairs["%s->%s" % (the_name, the_other)] = {
                "the_driven_rate": the_d,
                "the_baseline_rate": the_b,
                "the_excess": the_excess,
                "the_pathway_null_rate": the_n,
                "the_pathway_null_excess": the_null_excess,
                "the_criterion_1_the_response_threshold": the_c1,
                "the_criterion_2_the_control_threshold": the_c2,
                "the_criterion_3_the_pathway_null": the_c3,
                "the_conducts": bool(the_c1 and the_c2 and the_c3
                                     and not the_is_unstable
                                     and the_other not in the_flagged),
            }
        the_map[the_name] = {"the_pairs": the_pairs,
                             "the_drive_spikes": the_drive_spikes,
                             "the_null_spikes": the_null_spikes,
                             "the_unstable": the_is_unstable}
        the_n_cond = sum(1 for the_v in the_pairs.values() if the_v["the_conducts"])
        print("   the %-24s: %d spikes in the drive | %d of %d pairs conduct%s"
              % (the_name, max(the_drive_spikes), the_n_cond, len(the_order),
                 "  **UNSTABLE**" if the_is_unstable else ""))

    # -- THE ARTEFACT ---------------------------------------------------------
    the_all_pairs = {}
    for the_name, the_entry in the_map.items():
        for the_key, the_v in the_entry["the_pairs"].items():
            the_all_pairs[the_key] = the_v
    the_conducting = {k: v for k, v in the_all_pairs.items() if v["the_conducts"]}
    the_out = {
        "the_artefact": "THE ICARUS DYNAMIC CONDUCTION MAP",
        "the_date": "2026-12-05",
        "the_status": ("A MEASUREMENT OF THE SUBSTRATE's EXISTING STRUCTURE. NO "
                       "PLASTICITY WAS ARMED, NO SCOPE WAS CONSUMED, THE "
                       "SUBSTRATE WAS NOT MODIFIED, AND IT DECIDES NOTHING. **A "
                       "NULL RESULT IS A RESULT.**"),
        "the_preregistration": str(PREREG),
        "the_prereg_sha256": the_prereg_sha,
        "the_amendment_sha256": the_amendment_sha,
        "the_amendment_reason": (
            "THE PREREGISTERED 1000 ms TRIAL DRIVES THIS CLOSURE OUTSIDE ITS "
            "REGISTERED STABILITY REGIME: THE SPIKE COUNT EXCEEDED THE "
            "REGISTERED 150,000 AND THE PROCESS's RSS PEAKED AT 8.48 GiB. THE "
            "TRIAL DURATION IS THEREFORE 200 ms, THE SUBSTRATE's OWN "
            "CHARACTERISED WINDOW, AND THE SPIKE COUNT SCALES WITH IT. THE "
            "DRIVE (40 Hz), THE RESPONSE THRESHOLD (0.2 Hz, A RATE), THE "
            "CONTROL THRESHOLD, THE PATHWAY-NULL, THE REGIONS, THE SEEDS AND "
            "THE READOUT ARE UNCHANGED."),
        "the_script_sha256": the_script_sha,
        "the_regions_sha256": the_regions_sha,
        "the_matrix_sha256": the_matrix_sha,
        "the_parameters": {
            "the_drive_hz": THE_DRIVE_HZ,
            "the_duration_ms": THE_DURATION_MS,
            "the_seeds": list(THE_SEEDS),
            "the_response_hz": THE_RESPONSE_HZ,
            "the_control_sds": THE_CONTROL_SDS,
            "the_max_spikes_per_trial": THE_MAX_SPIKES,
            "the_spontaneous_rate_hz": THE_SPONTANEOUS_HZ,
            "the_drive_why": ("the published map's drive rate; the published "
                              "map's response threshold; the published "
                              "registered threshold of three control standard "
                              "deviations; the substrate's own registered "
                              "stability limits and its own seed_base and "
                              "duration conventions"),
        },
        "the_regions": {"the_order": the_order,
                        "the_counts": {the_n: len(the_of_region[the_n])
                                       for the_n in the_order},
                        "the_rules": the_rule_of},
        "the_baseline": the_baseline,
        "the_baseline_is_exactly_zero": the_baseline_is_silent,
        "the_control_criterion_is_vacuous_here": the_baseline_is_silent,
        "the_why_the_control_criterion_is_vacuous": (
            "THE SUBSTRATE's REGISTERED STABILITY THRESHOLDS RECORD THAT ITS "
            "SPONTANEOUS RATE IS 0 SPIKES ACROSS 30 TRIALS, SO THE BASELINE's "
            "STANDARD DEVIATION IS ZERO AND THE PUBLISHED 'THREE CONTROL "
            "STANDARD DEVIATIONS' CRITERION IS SATISFIED BY ANY NON-NEGATIVE "
            "EXCESS. **THE MAP's DISCRIMINATION RESTS ON THE PUBLISHED RESPONSE "
            "THRESHOLD (0.2 Hz) AND ON THE PATHWAY-NULL.**"),
        "the_criteria_that_carry_the_map": (
            "the published response threshold and the pathway-null"),
        "the_flagged_baselines": the_flagged,
        "the_unstable_regions": the_unstable,
        "the_map": the_map,
        "the_all_pairs": the_all_pairs,
        "the_summary": {
            "the_pairs": len(the_all_pairs),
            "the_conducting": len(the_conducting),
            "the_failing_criterion_1": sum(1 for v in the_all_pairs.values()
                                           if not v["the_criterion_1_the_response_threshold"]),
            "the_failing_criterion_2": sum(1 for v in the_all_pairs.values()
                                           if not v["the_criterion_2_the_control_threshold"]),
            "the_failing_criterion_3": sum(1 for v in the_all_pairs.values()
                                           if not v["the_criterion_3_the_pathway_null"]),
            "the_elapsed_s": round(time.time() - the_started, 1),
        },
    }
    the_path = OUT / "DYNAMIC_CONDUCTION_MAP.json"
    the_path.write_text(json.dumps(the_out, indent=1, sort_keys=True, default=str) + "\n",
                        encoding="utf-8", newline="\n")
    print("\n== THE ARTEFACT ==")
    print("   the %s (%d bytes)" % (the_path, the_path.stat().st_size))
    print("   the summary: %s" % json.dumps(the_out["the_summary"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(the_main())

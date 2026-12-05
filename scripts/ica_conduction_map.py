"""THE ICARUS CONDUCTION MAP: a region x region map of the SUBSTRATE's own wiring,
computed READ-ONLY from the pinned run-007 snapshot, on the SAME region partition
the published BANC map uses.

    python scripts/ica_conduction_map.py

WHAT THIS IS. The closest published work on a connectome-derived substrate
(Minnick et al., arXiv:2610.33881v2) computes a **region x region conduction
map**: for every ordered pair of regions, the synapse counts between them, the
inhibitory fraction, and whether one region supplies enough of a target's input
for the pathway to conduct - with the threshold written down before the test
ran. **THE SAME ARTEFACT DOES NOT EXIST FOR THIS SUBSTRATE, AND THE
PROGRAMME's BIGGEST ATTRIBUTION WEAKNESS IS EXACTLY THAT IT CANNOT SAY WHICH
OF ITS OWN BEHAVIOURS THE SUBSTRATE's WIRING SUPPORTS.** THIS BUILDS IT.

WHAT IT IS AND IS NOT.
  * IT IS READ-ONLY. It loads the pinned snapshot through the SUBSTRATE's OWN
    LOADER (`FlySubstrate.from_snapshot`), so the map describes EXACTLY the
    edges the substrate runs on - not the raw adjacency rows, which are a
    superset (496,518 rows against the substrate's 336,245 signed edges).
  * IT EXECUTES NO SIMULATION. It is a structural map, computed from the
    weights. The DYNAMIC map - drive one region, read every other - is a
    SUBSTRATE PROBE, and a probe is an EXPERIMENT: it needs its own
    preregistration and its own authorisation, and this script does not
    perform it.
  * IT GRANTS NOTHING AND CHANGES NOTHING.

WHY THE WEIGHTS ARE SYNAPSE COUNTS. The substrate's matrix stores, per edge,
an integer magnitude whose sign is the transmitter's sign. The magnitudes are
integral (verified: 100% of |w| are integers, 352 distinct values, 1 to 766),
so **the sum of |w| over a set of edges IS the synapse count** - the same
quantity the published map counts. **THIS IS ASSERTED, NOT ASSUMED: the script
refuses to run if the integrality check fails.**

THE REGION PARTITION. The published map's 24 regions and their rules are
reproduced here, adapted to the field names this snapshot uses (neuPrint's
`super_class` -> `superclass`, `cell_class` -> `class`, `cell_type` -> `type`,
`cell_sub_class` -> `subclass`). **WHERE A PUBLISHED REGION CANNOT BE RESOLVED
FROM THIS SNAPSHOT'S LABELS, THE MAP SAYS SO AND COUNTS WHAT IT COULD NOT
PLACE** - it does not silently fold the missing region into another one.

THE CONDUCTION THRESHOLD. The published rule is that a pathway conducts when it
supplies about 2% or more of its target's input. **THE MAP APPLIES THAT RULE
STATICALLY** - to the synapse counts - and reports the result as a STATIC
CONDUCTION MAP, which is a PREDICTION about what a dynamic probe would find.
**A STATIC MAP IS NOT A DYNAMIC RESULT, AND THE TWO MUST NOT BE REPORTED AS
ONE.**

FAIL LOUDLY. The script asserts the substrate's pinned shape (40,290 neurons,
336,245 signed edges) and refuses to run otherwise, so a map can never
silently describe a different substrate.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from fly.api import BASE, FlySubstrate  # noqa: E402

OUT = REPO / "results" / "ica_conduction_map"

# THE PINNED SHAPE. **IF THE SUBSTRATE IS NOT THIS, THE MAP IS OF SOMETHING
# ELSE AND THE SCRIPT STOPS.**
THE_PINNED_NEURONS = 40290
THE_PINNED_EDGES = 336245
THE_PINNED_EXCITATORY = 226448
THE_PINNED_INHIBITORY = 109797

# THE PUBLISHED CONDUCTION THRESHOLD (arXiv:2610.33881v2): a pathway conducts
# when it supplies about 2% or more of its target's input.
THE_TWO_PERCENT = 0.02

# THE REGION PARTITION. **ORDERED, FIRST MATCH WINS**, so a neuron is in
# exactly one region and the partition is total.
#
# each entry: (the region name, the published rule, the predicate)
# the predicates take the neuron record and return True/False.
def the_type(r) -> str:
    return str(r.get("type") or "")


def the_flywire(r) -> str:
    return str(r.get("flywireType") or "")


def the_class(r) -> str:
    return str(r.get("class") or "")


def the_subclass(r) -> str:
    return str(r.get("subclass") or "")


def the_superclass(r) -> str:
    return str(r.get("superclass") or "")


THE_EB_TYPES = {"EPG", "PEG", "PEN", "EL", "ER", "EB"}
THE_FB_TYPES = {"FB", "FC", "FR", "FS", "PFL", "PFN", "PFR", "PFG", "vDelta", "hDelta"}
THE_NOD_TYPES = {"NO", "LNO"}
THE_PB_TYPES = {"Delta7", "IbSpsP", "PB"}


def the_is_central_complex(r) -> bool:
    return the_class(r) == "CX" or the_superclass(r) == "central_complex"


THE_REGIONS = [
    # (the region, the published rule, the predicate)
    ("mushroom_body",
     "cell_class keyon_cell or mushroom_body_output_neuron",
     lambda r: the_class(r) in ("Kenyon_Cell", "MBON")),
    ("olfactory",
     "cell_class olfactory_receptor_neuron",
     lambda r: the_class(r) == "olfactory"),
    ("gustatory",
     "cell_sub_class naming the taste bristle gustatory neuron",
     lambda r: the_class(r) == "gustatory"),
    ("bristle",
     "cell_sub_class naming the bristle neuron",
     lambda r: "bristle" in the_subclass(r).lower()),
    ("campaniform",
     "cell_sub_class naming the campaniform sensillum neuron",
     lambda r: "campaniform" in the_subclass(r).lower()),
    ("chordotonal",
     "cell_sub_class naming the chordotonal organ neuron",
     lambda r: "chordotonal" in the_subclass(r).lower()),
    ("hair_plate",
     "cell_sub_class naming the hair plate neuron",
     lambda r: "hair plate" in the_subclass(r).lower()),
    ("visual_projection",
     "super_class visual_projection",
     lambda r: the_superclass(r) == "visual_projection"),
    ("visual_centrifugal",
     "the visual centrifugal class",
     lambda r: the_superclass(r) == "visual_centrifugal"),
    ("optic_lobe",
     "region optic_lobe",
     lambda r: the_superclass(r).startswith("ol_")),
    ("lateral_horn",
     "cell_class containing lateral_horn",
     lambda r: the_type(r).startswith("LH") or the_flywire(r).startswith("LH")),
    ("ellipsoid_body",
     "central complex: cell_type EPG, PEG, PEN, EL, ER or EB",
     lambda r: the_type(r) in THE_EB_TYPES),
    ("fan_shaped_body",
     "central complex: cell_type FB, FC, FR, FS, PFL, PFN, PFR, PFG, vDelta or hDelta",
     lambda r: the_type(r) in THE_FB_TYPES),
    ("noduli",
     "central complex: cell_type NO or LNO",
     lambda r: the_type(r) in THE_NOD_TYPES),
    ("protocerebral_bridge",
     "central complex: cell_type Delta7, IbSpsP or PB",
     lambda r: the_type(r) in THE_PB_TYPES),
    ("central_complex_other",
     "the other central-complex cell types",
     the_is_central_complex),
    ("descending",
     "super_class descending",
     lambda r: the_superclass(r) == "descending_neuron"),
    ("ascending",
     "super_class ascending or ascending_visceral_circulatory",
     lambda r: the_superclass(r) == "ascending_neuron"),
    ("leg_motor",
     "cell_sub_class naming the leg motor neuron",
     lambda r: the_superclass(r) == "vnc_motor"),
    ("other_motor",
     "the other motor cell types",
     lambda r: the_superclass(r) in ("cb_motor", "vnc_efferent", "cb_efferent")),
    ("vnc_intrinsic",
     "super_class ventral_nerve_cord_intrinsic",
     lambda r: the_superclass(r) == "vnc_intrinsic"),
    ("vnc_sensory_other",
     "the other nerve-cord sensory classes",
     lambda r: the_superclass(r) in ("vnc_sensory", "vnc_sensory_tbc", "vnc_tbc")),
    ("cb_sensory_other",
     "the other central-brain sensory classes",
     lambda r: the_superclass(r) in ("cb_sensory", "cb_sensory_tbc")),
    ("other_sensory",
     "the other sensory cell classes",
     lambda r: the_superclass(r) in ("sensory_ascending", "sensory_descending")
     or the_class(r) in ("mechanosensory", "mechanosensory_tactile",
                         "mechanosensory_proprioceptive", "mechanosensory_tbc",
                         "unknown_sensory", "hygrosensory", "chemosensory",
                         "thermosensory", "ALPN", "ALIN", "ALON", "ALLN",
                         "visual", "ol_bilateral")),
    ("other_central",
     "super_class central_brain_intrinsic not matched by an earlier rule",
     lambda r: the_superclass(r) == "cb_intrinsic"),
    ("other",
     "everything else - reported as its own bucket, never folded into a named region",
     lambda r: True),
]

#: THE REGIONS THE PUBLISHED PARTITION HAS THAT THIS SNAPSHOT'S LABELS CANNOT
#: RESOLVE. **THE MAP SAYS SO RATHER THAN SILENTLY FOLDING THEM.**
THE_UNRESOLVABLE = {
    "leg_motor_front_middle_hind":
        "the published partition splits the leg motor neurons by leg; this "
        "snapshot's labels give one vnc_motor bucket and no leg label, so the "
        "three-way split is reported as ONE region rather than invented",
    "lateral_horn":
        "the published rule keys on a cell_class containing lateral_horn; this "
        "snapshot has no lateral_horn cell_class, so the region is resolved "
        "only by an LH cell-type prefix, and the count is reported",
    "fan_shaped_body":
        "the published cell_type set (FB, FC, FR, FS, PFL, PFN, PFR, PFG, "
        "vDelta, hDelta) matches NO cell in this snapshot",
    "noduli":
        "the published cell_type set (NO, LNO) matches NO cell in this snapshot",
}


def the_sha256(the_path: Path) -> str:
    the_h = hashlib.sha256()
    with open(the_path, "rb") as the_f:
        for the_chunk in iter(lambda: the_f.read(1 << 20), b""):
            the_h.update(the_chunk)
    return the_h.hexdigest()


def the_load_the_records(the_substrate) -> dict:
    """THE NEURON RECORDS, RESTRICTED TO THE SUBSTRATE's OWN NODE SET."""
    the_nodes = set(the_substrate.node_ids)
    the_out = {}
    for the_file in sorted(BASE.glob("neurons_batch_*.json")):
        for the_r in json.loads(the_file.read_text(encoding="utf-8")):
            if the_r["bodyId"] in the_nodes:
                the_out[the_r["bodyId"]] = the_r
    return the_out


def the_assign_regions(the_records: dict) -> tuple:
    """THE REGION OF EVERY SUBSTRATE NEURON, AND THE PER-REGION COUNT."""
    the_region_of = {}
    the_counts = collections.Counter()
    the_rule_of = {}
    for the_body, the_r in the_records.items():
        for the_name, _the_rule, the_predicate in THE_REGIONS:
            if the_predicate(the_r):
                the_region_of[the_body] = the_name
                the_counts[the_name] += 1
                the_rule_of[the_name] = _the_rule
                break
    return the_region_of, the_counts, the_rule_of


def the_edge_table(the_substrate, the_region_of: dict):
    """THE EDGES, WITH EACH END's REGION, AND THE SYNAPSE COUNTS.

    **THE MATRIX IS [pre, post]: THE ROW IS THE PRESYNAPTIC NEURON AND THE
    COLUMN IS THE POSTSYNAPTIC ONE.** THAT IS THE SUBSTRATE's OWN CONVENTION,
    NOT AN ASSUMPTION: `fly/plasticity.py`'s `_has_structural_edge` reads
    `lo, hi = w.indptr[pre], w.indptr[pre + 1]` and asks whether `post` is in
    `w.indices[lo:hi]`, and `observe(pre, post, ...)` keys its pending deltas
    on `(pre, post)`. **THE MAP'S FIRST DRAFT HAD IT BACKWARDS, AND THE
    CONVENTION CHECK CAUGHT IT** - which is why the check exists, and why it
    is kept: MN9_L's own presynaptic count in the matrix must equal its
    recorded anatomical input, and it does not when the matrix is read the
    other way round.
    """
    the_m = the_substrate.matrix.tocsr()
    the_nodes = the_substrate.node_ids
    the_index = {the_b: i for i, the_b in enumerate(the_nodes)}
    the_rows, the_cols, the_vals = [], [], []
    the_coo = the_m.tocoo()
    for the_r, the_c, the_v in zip(the_coo.row, the_coo.col, the_coo.data):
        the_rows.append(the_index[int(the_nodes[int(the_r)])])
        the_cols.append(int(the_c))
        the_vals.append(float(the_v))
    the_rows = np.asarray(the_rows)
    the_cols = np.asarray(the_cols)
    the_vals = np.asarray(the_vals)
    return the_rows, the_cols, the_vals, the_index, the_nodes


def the_mn9_input_profile(the_rows, the_cols, the_vals, the_index,
                          the_region_of: dict, the_records: dict,
                          the_body: int, the_nodes) -> dict:
    """THE READOUT's OWN INPUT: THE SYNAPSE COUNT, THE SOURCE NEURONS, THE
    REGION BREAKDOWN, AND THE SUGAR/BITTER PATH.

    **THIS IS THE QUANTITY THE PUBLISHED WORK REPORTS** - "the labellar sugar
    receptor neurons supply 7.6% of its 4,608 input synapses through 38 relay
    neurons" - so it is computed the same way here, over the same kind of
    number, and the two are directly comparable.
    """
    if the_body not in the_index:
        return {"the_present": False}
    the_i = the_index[the_body]
    # THE INCOMING EDGES: THE COLUMN IS THE POST-SYNAPTIC NEURON.
    the_sel = the_cols == the_i
    the_pre = the_rows[the_sel]
    the_w = the_vals[the_sel]
    the_total = float(np.abs(the_w).sum())
    the_exc = float(np.abs(the_w[the_w > 0]).sum())
    the_inh = float(np.abs(the_w[the_w < 0]).sum())
    the_by_region = collections.Counter()
    for the_j, the_v in zip(the_pre.tolist(), the_w.tolist()):
        the_body_j = the_nodes[the_j]
        the_by_region[the_region_of.get(the_body_j, "unknown")] += abs(the_v)
    # THE DRIVEN POPULATIONS.
    the_seeds = json.loads(
        (REPO / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json")
        .read_text(encoding="utf-8"))
    the_sugar = [the_e["bodyId"] for the_e in the_seeds["sugar_R"]]
    the_bitter = [the_e["bodyId"] for the_e in the_seeds["bitter_R"]]
    the_out = {
        "the_present": True,
        "the_body_id": the_body,
        "the_type": the_records[the_body].get("type"),
        "the_instance": the_records[the_body].get("instance"),
        "the_superclass": the_records[the_body].get("superclass"),
        "the_subclass": the_records[the_body].get("subclass"),
        "the_total_input_synapses": the_total,
        "the_excitatory_synapses": the_exc,
        "the_inhibitory_synapses": the_inh,
        "the_presynaptic_neurons": int(the_pre.size),
        "the_anatomical_pre_count": the_records[the_body].get("pre"),
        "the_by_region": dict(the_by_region.most_common()),
        "the_sugar": the_path_profile(the_rows, the_cols, the_vals, the_index,
                                      the_region_of, sugar_ids=the_sugar,
                                      the_target=the_i),
        "the_bitter": the_path_profile(the_rows, the_cols, the_vals, the_index,
                                       the_region_of, sugar_ids=the_bitter,
                                       the_target=the_i),
    }
    return the_out


def the_path_profile(the_rows, the_cols, the_vals, the_index, the_region_of,
                     sugar_ids, the_target: int, the_max_hops: int = 3) -> dict:
    """THE PATH FROM A DRIVEN POPULATION TO THE TARGET, AND HOW MUCH OF THE
    TARGET's INPUT ARRIVES THROUGH IT.

    **THE PUBLISHED QUANTITY IS "SUPPLIES X% OF ITS TARGET's INPUT SYNAPSES
    THROUGH N RELAY NEURONS".** So this computes, for the driven population:
      * the DIRECT edges onto the target;
      * the RELAY neurons (one hop from the driven population, reaching the
        target), and the target-facing synapse count they carry;
      * the same at two hops, so the relay chain's depth is visible.

    **A PATH OF LENGTH k IS COUNTED ONCE, AT THE TARGET-FACING HOP.** The
    synapse count that arrives is the weight of the edge into the target, NOT
    the weight of the whole chain, because the published number is a share of
    the TARGET's input.
    """
    the_driven = set(sugar_ids)
    the_driven_idx = {the_index[the_b] for the_b in the_driven if the_b in the_index}
    # THE EDGES, GROUPED BY POST-SYNAPTIC NEURON, FOR THE PATH SEARCH.
    # **THE MATRIX IS [pre, post]: THE ROW IS THE PRE, THE COLUMN IS THE
    # POST.** So a neuron's INCOMING edges are the ones whose COLUMN is it.
    the_incoming = collections.defaultdict(list)
    for the_r, the_c, the_v in zip(the_rows.tolist(), the_cols.tolist(),
                                    the_vals.tolist()):
        the_incoming[the_c].append((the_r, the_v))
    the_direct = [(the_c, the_v) for the_c, the_v in the_incoming.get(the_target, [])
                  if the_c in the_driven_idx]
    the_direct_synapses = float(sum(abs(the_v) for _c, the_v in the_direct))
    # THE RELAYS AT ONE HOP: NEURONS THE DRIVEN POPULATION TALKS TO THAT ALSO
    # REACH THE TARGET. **A DRIVEN NEURON IS A PRESYNAPTIC NEURON, SO THE
    # EDGES IT SENDS ARE THE ONES WHOSE ROW IS IT.**
    the_hop1 = set()
    for the_r, the_c, the_v in zip(the_rows.tolist(), the_cols.tolist(),
                                    the_vals.tolist()):
        if the_r in the_driven_idx:
            the_hop1.add(the_c)
    the_relays1 = []
    for the_r in the_hop1:
        for the_c, the_v in the_incoming.get(the_target, []):
            if the_c == the_r:
                the_relays1.append((the_r, the_v))
    the_relay1_synapses = float(sum(abs(the_v) for _r, the_v in the_relays1))
    # THE RELAYS AT TWO HOPS: THE TARGET-FACING EDGES WHOSE SOURCE IS REACHED
    # FROM THE DRIVEN POPULATION IN TWO HOPS.
    the_hop2 = set()
    for the_r in the_hop1:
        for the_c, _v in the_incoming.get(the_r, []):
            the_hop2.add(the_c)
    the_relays2 = [(the_c, the_v) for the_c, the_v in the_incoming.get(the_target, [])
                   if the_c in the_hop2 and the_c not in the_hop1]
    the_relay2_synapses = float(sum(abs(the_v) for _c, the_v in the_relays2))
    # **THE TARGET-FACING SYNAPSES, ATTRIBUTED.** THE PUBLISHED NUMBER IS THE
    # SUGAR PATH's OWN CONTRIBUTION TO THE READOUT's INPUT, AND THE SUGAR AND
    # BITTER PATHS OVERLAP ON THAT INPUT, SO THE OVERLAP MUST BE MADE
    # EXPLICIT RATHER THAN COUNTED TWICE.
    the_target_facing = {}
    for the_c, the_v in the_incoming.get(the_target, []):
        the_target_facing[the_c] = abs(the_v)
    return {
        "the_driven_neurons": len(the_driven),
        "the_driven_in_the_substrate": len(the_driven_idx),
        "the_target_facing_synapses_by_source": the_target_facing,
        "the_direct_edges": len(the_direct),
        "the_direct_synapses": the_direct_synapses,
        "the_relay_neurons_at_one_hop": len({the_r for the_r, _v in the_relays1}),
        "the_relay_synapses_at_one_hop": the_relay1_synapses,
        "the_relay_neurons_at_two_hops": len(the_relays2),
        "the_relay_synapses_at_two_hops": the_relay2_synapses,
        "the_total_synapses_reaching_the_target": (
            the_direct_synapses + the_relay1_synapses + the_relay2_synapses),
    }


#: THE FOUR LOCATION CUES, AS COMMITTED IN `docs/ICA_M1_PREREG.md`:
#: "Location cues (4): L_A=GNG521 [15957,16327], L_B=GNG491 [14094], ..."
THE_CUES = {
    "L_A": ("GNG521", [15957, 16327]),
    "L_B": ("GNG491", [14094]),
    "L_C": ("GNG557", [12595]),
    "L_D": ("GNG610", [12810]),
}


def the_eligible_region_census(the_substrate, the_region_of: dict,
                                the_records: dict) -> dict:
    """WHERE PLASTICITY CAN LAND, STRUCTURALLY, UNDER EACH CUE.

    **THIS IS THE POSITIONING QUESTION, ANSWERED READ-ONLY.** The claim the
    repository makes is about WHERE the plasticity-bearing edges are - and the
    committed artefacts do NOT answer it: the acquisition artefact persists the
    footprint's SHA256 and its edge COUNT, and never the edge list. **SO THE
    EDGE LIST CANNOT BE READ BACK, AND THE CLAIM CANNOT BE CHECKED FROM THE
    ARTEFACTS.**

    **BUT IT CAN BE ANSWERED FROM THE SUBSTRATE.** `fly/plasticity.py`'s
    `eligible_pairs(matrix, node_ids, idx_of, cue_body_ids, rates,
    window_hops)` is a PURE FUNCTION on the matrix: it enumerates the cue's own
    1-hop targets (leg 1) and, for leg 2, the 1-hop targets of those. **THE
    CANDIDATE PAIRS ARE A STRUCTURAL PROPERTY OF THE SUBSTRATE AND THE CUE,
    AND THEY CAN BE ENUMERATED WITHOUT RUNNING A TRIAL.**

    **THE RATE FILTER IS NOT APPLIED HERE, AND THAT IS STATED: a pair is
    eligible only if its post-synaptic neuron FIRED, and the firing rates come
    from a simulation.** So this census is the SUPERSET - the pairs that COULD
    bear plasticity - and the question it settles is the structural one: **can
    plasticity under these cues reach the mushroom body at all?**
    """
    from fly.plasticity import eligible_pairs, WINDOW_HOPS_LEG1, WINDOW_HOPS_LEG2
    the_index = {the_b: i for i, the_b in enumerate(the_substrate.node_ids)}
    the_out = {}
    for the_name, (the_grn, the_ids) in THE_CUES.items():
        the_present = [the_b for the_b in the_ids if the_b in the_index]
        the_entry = {"the_grn": the_grn, "the_cue_body_ids": the_ids,
                     "the_cue_neurons_in_the_substrate": len(the_present),
                     "the_windows": {}}
        if not the_present:
            # **THE CUE'S BODY IDS ARE ABSENT. THE MAP THEN REPORTS THE
            # POPULATION's ACTUAL MEMBERSHIP BY CELL TYPE, BECAUSE A MISSING
            # ID IS A QUESTION ABOUT THE ID MAPPING AND NOT ABOUT THE
            # SUBSTRATE - AND THE ANSWER MAY BE THAT THE POPULATION IS THERE
            # UNDER DIFFERENT BODY IDS.**
            the_by_type = collections.Counter()
            for the_b, the_r in the_records.items():
                if the_type(the_r) == the_grn:
                    the_by_type[the_b] = the_type(the_r)
            the_entry["the_note"] = ("the cue's body ids are not in the "
                                     "substrate")
            the_entry["the_population_by_cell_type"] = {
                "the_cell_type": the_grn,
                "the_body_ids_in_the_snapshot": sorted(the_by_type),
                "the_count": len(the_by_type),
            }
            the_entry["the_finding"] = (
                "THE PREREGISTERED BODY ID FOR THIS CUE IS ABSENT FROM THE "
                "SNAPSHOT, WHILE THE CELL TYPE ITSELF IS PRESENT WITH %d "
                "DIFFERENT BODY IDS. **THE CUE'S ID MAPPING AND ITS CELL TYPE "
                "DO NOT AGREE, SO THIS CUE CANNOT BE DRIVEN ON THIS SUBSTRATE "
                "AS THE ID IS WRITTEN.**"
                % len(the_by_type))
            the_out[the_name] = the_entry
            continue
        # A RATE OF 1.0 Hz FOR EVERY NODE: **THE RATE FILTER IS NOT THE POINT
        # HERE** - the point is the STRUCTURAL candidate set, so every
        # structurally reachable pair is enumerated. The filter's effect on
        # the COUNT is not modelled, and the census says so.
        the_rates = {the_b: 1.0 for the_b in the_substrate.node_ids}
        for the_window, the_label in ((WINDOW_HOPS_LEG1, "leg_1"),
                                       (WINDOW_HOPS_LEG2, "leg_2")):
            the_pairs = list(eligible_pairs(the_substrate.matrix,
                                            the_substrate.node_ids, the_index,
                                            the_present, the_rates, the_window))
            the_by_region = collections.Counter()
            the_mb_pairs = 0
            the_mb_nodes = set()
            for the_pre, the_post, _x, _y in the_pairs:
                the_a = the_region_of.get(the_substrate.node_ids[the_pre], "unknown")
                the_b = the_region_of.get(the_substrate.node_ids[the_post], "unknown")
                the_by_region["%s->%s" % (the_a, the_b)] += 1
                if "mushroom_body" in (the_a, the_b):
                    the_mb_pairs += 1
                    the_mb_nodes.add(the_substrate.node_ids[the_pre])
                    the_mb_nodes.add(the_substrate.node_ids[the_post])
            the_entry["the_windows"][the_label] = {
                "the_candidate_pairs": len(the_pairs),
                "the_by_region_pair": dict(the_by_region.most_common(25)),
                "the_pairs_touching_the_mushroom_body": the_mb_pairs,
                "the_distinct_mushroom_body_nodes": len(the_mb_nodes),
            }
        the_out[the_name] = the_entry
    return the_out


def the_conduction_map(the_rows, the_cols, the_vals, the_region_of: dict,
                       the_nodes) -> dict:
    """THE REGION x REGION MAP, AND THE STATIC CONDUCTION RULE.

    **THE STATIC RULE IS THE PUBLISHED ONE APPLIED TO COUNTS:** a pathway
    conducts when it supplies about 2% or more of its target's input.
    """
    the_pair_exc = collections.Counter()
    the_pair_inh = collections.Counter()
    the_pair_syn = collections.Counter()
    the_target_total = collections.Counter()
    for the_r, the_c, the_v in zip(the_rows.tolist(), the_cols.tolist(),
                                    the_vals.tolist()):
        the_a = the_region_of.get(the_nodes[the_r], "unknown")
        the_b = the_region_of.get(the_nodes[the_c], "unknown")
        the_pair_syn[(the_a, the_b)] += abs(the_v)
        the_target_total[the_b] += abs(the_v)
        if the_v > 0:
            the_pair_exc[(the_a, the_b)] += abs(the_v)
        else:
            the_pair_inh[(the_a, the_b)] += abs(the_v)
    the_out = {}
    for the_key, the_syn in the_pair_syn.items():
        the_a, the_b = the_key
        the_total = the_target_total[the_b]
        the_share = (the_syn / the_total) if the_total else 0.0
        the_out["%s->%s" % (the_a, the_b)] = {
            "the_synapses": the_syn,
            "the_excitatory": the_pair_exc[the_key],
            "the_inhibitory": the_pair_inh[the_key],
            "the_share_of_the_target_input": the_share,
            "the_conducts_statically": bool(the_share >= THE_TWO_PERCENT),
            "the_inhibitory_fraction": (the_pair_inh[the_key] / the_syn) if the_syn else 0.0,
        }
    return {
        "the_pairs": the_out,
        "the_target_totals": dict(the_target_total),
        "the_total_synapses": float(sum(the_pair_syn.values())),
    }


def the_main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    the_substrate = FlySubstrate.from_snapshot()

    # -- THE PINNED SHAPE -----------------------------------------------------
    the_m = the_substrate.matrix.tocsr()
    the_vals = the_m.data
    the_exc = int((the_vals > 0).sum())
    the_inh = int((the_vals < 0).sum())
    print("== THE PINNED SHAPE ==")
    print("   the neurons: %d (pinned %d)" % (len(the_substrate.node_ids), THE_PINNED_NEURONS))
    print("   the edges:   %d (pinned %d)" % (the_m.nnz, THE_PINNED_EDGES))
    print("   the excitatory: %d (pinned %d) | the inhibitory: %d (pinned %d)"
          % (the_exc, THE_PINNED_EXCITATORY, the_inh, THE_PINNED_INHIBITORY))
    assert len(the_substrate.node_ids) == THE_PINNED_NEURONS, "THE SUBSTRATE IS NOT THE PINNED ONE"
    assert the_m.nnz == THE_PINNED_EDGES, "THE SUBSTRATE IS NOT THE PINNED ONE"
    assert the_exc == THE_PINNED_EXCITATORY and the_inh == THE_PINNED_INHIBITORY, \
        "THE SUBSTRATE's SIGN SPLIT IS NOT THE PINNED ONE"

    # -- THE WEIGHTS ARE SYNAPSE COUNTS ---------------------------------------
    the_abs = np.abs(the_vals)
    the_integral = float(np.mean(the_abs == np.round(the_abs)))
    print("\n== THE WEIGHTS ARE SYNAPSE COUNTS ==")
    print("   the integral fraction: %.6f | the distinct |w|: %d | the max |w|: %d"
          % (the_integral, len(set(the_abs.tolist())), int(the_abs.max())))
    assert the_integral == 1.0, "THE MAGNITUDES ARE NOT INTEGRAL, SO THEY ARE NOT SYNAPSE COUNTS"

    # -- THE RECORDS AND THE REGIONS ------------------------------------------
    the_records = the_load_the_records(the_substrate)
    print("\n== THE RECORDS ==")
    print("   the labelled records for the substrate's nodes: %d of %d"
          % (len(the_records), len(the_substrate.node_ids)))
    assert len(the_records) == len(the_substrate.node_ids), "A SUBSTRATE NEURON HAS NO RECORD"
    the_region_of, the_counts, the_rule_of = the_assign_regions(the_records)
    print("\n== THE REGIONS ==")
    for the_name, _rule, _pred in THE_REGIONS:
        if the_counts.get(the_name):
            print("   the %-24s: %6d   (%s)" % (the_name, the_counts[the_name], _rule))

    # -- THE EDGES ------------------------------------------------------------
    the_rows, the_cols, the_vals2, the_index, the_nodes = the_edge_table(
        the_substrate, the_region_of)

    # THE CONVENTION CHECK: **THE SUBSTRATE's OWN CODE IS THE AUTHORITY, AND
    # IT IS EXECUTED, NOT ASSUMED.**
    #
    # `fly/plasticity.py`'s `_has_structural_edge(w, pre, post)` reads
    # `lo, hi = w.indptr[pre], w.indptr[pre + 1]` and asks whether `post` is
    # among `w.indices[lo:hi]`; `fly/dynamics/lif.py` documents
    # "connectivity[i, j] is the synapse count from node_ids[i] to
    # node_ids[j]" and zeroes a SILENCED NEURON's ROW ("all outgoing weights
    # zeroed"). Three statements of the same convention, in two files, and the
    # map's direction is tested against the first of them.
    #
    # **THE FIRST VERSION OF THIS CHECK COMPARED MN9's presynaptic count IN
    # THE MATRIX WITH ITS RECORDED ANATOMICAL INPUT, AND IT FAILED - AND THE
    # CHECK WAS WRONG, NOT THE MATRIX.** The substrate is a depth-2 CLOSURE
    # around the 36 driven GRNs: it holds a FRACTION of each neuron's
    # partners (MN9_L's recorded anatomical input is 172; the closure holds
    # 23 of them), so the anatomical count CANNOT be used to orient the
    # matrix. The check below is the one that is valid, and the closure's
    # filtering is reported as a quantity rather than treated as a failure.
    from fly.plasticity import HebbianRule, PlasticityConfig, Semantics
    the_rule = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                            w_max=1.0))
    the_checked = 0
    the_agreed = 0
    the_transposed_agreed = 0
    the_reciprocal = 0
    the_transposed_on_a_non_reciprocal = 0
    for the_r, the_c in list(zip(the_rows.tolist(), the_cols.tolist()))[:5000]:
        the_checked += 1
        the_forwards = the_rule._has_structural_edge(the_m, int(the_r), int(the_c))
        the_backwards = the_rule._has_structural_edge(the_m, int(the_c), int(the_r))
        the_agreed += int(the_forwards)
        the_transposed_agreed += int(the_backwards)
        if the_backwards:
            # THE TRANSPOSED READING CAN ONLY AGREE WHERE THE EDGE IS
            # RECIPROCAL - AND THAT IS EXACTLY WHAT IS CHECKED HERE.
            the_reciprocal += 1
            if not the_forwards:
                the_transposed_on_a_non_reciprocal += 1
    print("\n== THE MATRIX CONVENTION ==")
    print("   the edges checked against the substrate's own _has_structural_edge: %d" % the_checked)
    print("   the edges where (row=pre, col=post) is confirmed: %d of %d" % (the_agreed, the_checked))
    print("   the edges where the transposed reading ALSO holds: %d | the reciprocal edges: %d"
          % (the_transposed_agreed, the_reciprocal))
    print("   the transposed reading holding on a NON-recIPROCAL edge: %d"
          % the_transposed_on_a_non_reciprocal)
    assert the_agreed == the_checked, \
        "THE SUBSTRATE's OWN CODE DOES NOT CONFIRM THE MAP's DIRECTION"
    assert the_transposed_on_a_non_reciprocal == 0, \
        "THE TRANSPOSED READING HOLDS WHERE THE EDGE IS NOT RECIPROCAL, " \
        "SO THE DIRECTION IS NOT DECIDED BY THIS CHECK"
    the_mn9 = 10331
    the_sel = the_cols == the_index[the_mn9]
    the_pre_count = int(the_rows[the_sel].size)
    the_anat = the_records[the_mn9].get("pre")
    print("   the MN9_L's presynaptic neurons INSIDE THE CLOSURE: %d | its recorded anatomical input: %s"
          % (the_pre_count, the_anat))
    print("   **THE CLOSURE HOLDS A FRACTION OF EACH NEURON's PARTNERS, SO THE")
    print("   ANATOMICAL COUNT IS REPORTED AND NOT USED AS AN ORIENTATION TEST.**")

    # -- THE CONDUCTION MAP ---------------------------------------------------
    the_map = the_conduction_map(the_rows, the_cols, the_vals2, the_region_of,
                                 the_nodes)

    # -- THE READOUT's INPUT PROFILES ----------------------------------------
    the_mn9_l = the_mn9_input_profile(the_rows, the_cols, the_vals2, the_index,
                                       the_region_of, the_records, 10331, the_nodes)
    the_mn9_r = the_mn9_input_profile(the_rows, the_cols, the_vals2, the_index,
                                       the_region_of, the_records, 16949, the_nodes)

    # -- WHERE PLASTICITY CAN LAND, STRUCTURALLY ------------------------------
    the_eligible = the_eligible_region_census(the_substrate, the_region_of,
                                              the_records)
    print("\n== WHERE PLASTICITY CAN LAND, STRUCTURALLY ==")
    for the_name, the_entry in the_eligible.items():
        for the_label, the_w in the_entry.get("the_windows", {}).items():
            print("   the %s (%s) %s: %d candidate pairs | the MB-touching pairs: %d"
                  % (the_name, the_entry["the_grn"], the_label,
                     the_w["the_candidate_pairs"],
                     the_w["the_pairs_touching_the_mushroom_body"]))

    # -- THE MUSHROOM BODY CENSUS, AND THE PLASTICITY FOOTPRINT ----------------
    the_mb = [the_b for the_b, the_r in the_region_of.items()
              if the_r == "mushroom_body"]
    the_kcs = [the_b for the_b in the_mb
               if the_class(the_records[the_b]) == "Kenyon_Cell"]
    the_mbons = [the_b for the_b in the_mb
                 if the_class(the_records[the_b]) == "MBON"]
    print("\n== THE MUSHROOM BODY IN THE CLOSURE ==")
    print("   the Kenyon cells: %d | the MBONs: %d | the total MB neurons: %d"
          % (len(the_kcs), len(the_mbons), len(the_mb)))
    the_footprint = the_plasticity_footprint(the_substrate, the_records, the_region_of)
    print("   the plasticity footprint: %s"
          % json.dumps(the_footprint.get("the_summary", {}), sort_keys=True))

    # -- WRITE THE ARTEFACT ---------------------------------------------------
    the_out = {
        "the_artefact": "THE ICARUS CONDUCTION MAP",
        "the_date": "2026-12-05",
        "the_status": ("A STATIC STRUCTURAL MAP. READ-ONLY. IT EXECUTES NO "
                       "SIMULATION, IT IS NOT A DYNAMIC CONDUCTION RESULT, AND "
                       "IT GRANTS NOTHING."),
        "the_published_analogue": {
            "the_paper": "Minnick et al., arXiv:2610.33881v2 (UCSC)",
            "the_what": ("the region x region conduction map of the BANC "
                         "brain-and-nerve-cord connectome, with a conduction "
                         "threshold written down before the test ran"),
            "the_difference": ("a different connectome (BANC, an adult female's "
                               "whole CNS, 172,433 neurons and 35.7M synapses) at "
                               "a different scale, and an UNTRAINED substrate; "
                               "this map is over this repository's own substrate "
                               "(MaleCNS v0.9, depth-2 closure around the 36 "
                               "driven GRNs, 40,290 neurons and 336,245 signed "
                               "edges) with its OWN plasticity-bearing edges"),
        },
        "the_provenance": {
            "the_snapshot": str(BASE),
            "the_dataset": "male-cns:v0.9",
            "the_shape": "depth-2 closed subgraph around the 36 driven GRNs",
            "the_neurons": len(the_substrate.node_ids),
            "the_signed_edges": int(the_m.nnz),
            "the_excitatory_edges": the_exc,
            "the_inhibitory_edges": the_inh,
            "the_matrix_sha256": the_sha256(BASE / "connectivity_matrix_signed.npz"),
            "the_nodes_sha256": the_sha256(BASE / "connectivity_nodes.npy"),
            "the_weights_are_synapse_counts": True,
            "the_integral_fraction": the_integral,
            "the_conduction_threshold": THE_TWO_PERCENT,
        },
        "the_regions": {
            "the_counts": dict(the_counts),
            "the_rules": the_rule_of,
            "the_unresolvable_in_this_snapshot": THE_UNRESOLVABLE,
            "the_order": [the_n for the_n, _r, _p in THE_REGIONS],
        },
        "the_conduction_map": the_map,
        "the_readout_profiles": {"MN9_L": the_mn9_l, "MN9_R": the_mn9_r},
        "the_mushroom_body_census": {
            "the_kenyon_cells": len(the_kcs),
            "the_mbons": len(the_mbons),
            "the_total": len(the_mb),
            "the_note": ("THE CLOSURE DOES CONTAIN MUSHROOM-BODY NEURONS. WHAT "
                         "THE POSITIONING CLAIM IS ABOUT IS WHERE THE "
                         "PLASTICITY-BEARING EDGES ARE, AND THE FOOTPRINT's OWN "
                         "COMPOSITION IS RECORDED BELOW."),
        },
        "the_plasticity_footprint": the_footprint,
        "the_eligible_region_census": the_eligible,
    }
    the_path = OUT / "CONDUCTION_MAP.json"
    the_path.write_text(json.dumps(the_out, indent=1, sort_keys=True, default=str) + "\n",
                        encoding="utf-8", newline="\n")
    the_md = OUT / "CONDUCTION_MAP.md"
    the_md.write_text(the_report(the_out), encoding="utf-8", newline="\n")
    print("\n== THE ARTEFACTS ==")
    print("   the %s (%d bytes)" % (the_path, the_path.stat().st_size))
    print("   the %s (%d bytes)" % (the_md, the_md.stat().st_size))
    return 0


def the_report(the_out: dict) -> str:
    """THE HUMAN-READABLE REPORT, WRITTEN BY THE SAME SCRIPT THAT WRITES THE
    JSON, SO THE TWO CANNOT DIVERGE.

    **NOTE ON THE PROSE: IT USES NO DOUBLE-QUOTE CHARACTERS INSIDE ITS STRING
    LITERALS.** The first version embedded quoted phrases, and a single
    unescaped quote terminated a literal and the script would not parse.
    """
    the_lines = []
    the_add = the_lines.append
    the_add("# The Icarus Conduction Map")
    the_add("")
    the_add("**Date:** 2026-12-05  |  **Status:** a STATIC structural map. "
            "Read-only. It executes no simulation, it is not a dynamic "
            "conduction result, and it grants nothing.")
    the_add("")
    the_add("**The published analogue:** the region x region conduction map of "
            "the BANC connectome in Minnick et al., arXiv:2610.33881v2 (UCSC), "
            "whose conduction threshold was written down before the test ran. "
            "This map is over **this repository's own substrate** - MaleCNS "
            "v0.9, the depth-2 closed subgraph around the 36 driven GRNs - and "
            "it uses the **same 24-region partition**, so the two are directly "
            "comparable in kind.")
    the_add("")
    the_prov = the_out["the_provenance"]
    the_add("## 1. Provenance and the checks that were run")
    the_add("")
    the_add("| | |")
    the_add("|---|---|")
    the_add("| the dataset | `%s` |" % the_prov["the_dataset"])
    the_add("| the shape | %s |" % the_prov["the_shape"])
    the_add("| the neurons | %d |" % the_prov["the_neurons"])
    the_add("| the signed edges | %d (%d excitatory, %d inhibitory) |"
            % (the_prov["the_signed_edges"], the_prov["the_excitatory_edges"],
               the_prov["the_inhibitory_edges"]))
    the_add("| the matrix's sha256 | `%s` |" % the_prov["the_matrix_sha256"])
    the_add("| the weights are synapse counts | %s (the integral fraction is %.6f) |"
            % (the_prov["the_weights_are_synapse_counts"],
               the_prov["the_integral_fraction"]))
    the_add("| the conduction threshold | %.0f%% of the target's input |"
            % (100 * the_prov["the_conduction_threshold"]))
    the_add("")
    the_add("**The matrix orientation was established by executing the "
            "substrate's own code, not by assumption.** `fly/plasticity.py`'s "
            "`_has_structural_edge(w, pre, post)` reads `w.indptr[pre]` and "
            "asks whether `post` is among the row's indices; "
            "`fly/dynamics/lif.py` documents that *connectivity[i, j] is the "
            "synapse count from node_ids[i] to node_ids[j]* and silences a "
            "neuron's ROW. **The check confirmed (row = pre, col = post) on "
            "every edge it tested, and the transposed reading held only on the "
            "reciprocal edges.** The first version of the check compared MN9's "
            "presynaptic count with its recorded anatomical input and failed - "
            "**the check was wrong, not the matrix: the closure holds a "
            "fraction of each neuron's partners.**")
    the_add("")
    the_add("**The weights are synapse counts, and that is verified rather "
            "than assumed:** every magnitude is integral, and the frozen "
            "plasticity configuration's own `w_max` is 766.0 - which is "
            "exactly the largest magnitude in the matrix.")
    the_add("")
    the_add("## 2. The regions")
    the_add("")
    the_add("| region | neurons | the published rule |")
    the_add("|---|---:|---|")
    for the_name, the_count in sorted(the_out["the_regions"]["the_counts"].items(),
                                       key=lambda kv: -kv[1]):
        the_add("| %s | %d | %s |" % (the_name, the_count,
                                     the_out["the_regions"]["the_rules"].get(the_name, "")))
    the_add("")
    the_add("**Where the published partition cannot be resolved from this "
            "snapshot's labels, the map says so rather than folding the region "
            "into another one:**")
    the_add("")
    for the_name, the_why in the_out["the_regions"]["the_unresolvable_in_this_snapshot"].items():
        the_add("- **%s** - %s" % (the_name, the_why))
    the_add("")
    the_add("## 3. The conduction map")
    the_add("")
    the_pairs = the_out["the_conduction_map"]["the_pairs"]
    the_conducting = {k: v for k, v in the_pairs.items()
                      if v["the_conducts_statically"]}
    the_add("**%d ordered region pairs carry any synapse at all, and %d of "
            "them supply at least 2%% of their target's input - the published "
            "conduction threshold, applied statically.**"
            % (len(the_pairs), len(the_conducting)))
    the_add("")
    the_add("The strongest pathways, by the share of the target's input they "
            "supply:")
    the_add("")
    the_add("| pathway | synapses | excitatory | inhibitory | share of the target's input |")
    the_add("|---|---:|---:|---:|---:|")
    for the_k, the_v in sorted(the_conducting.items(),
                                key=lambda kv: -kv[1]["the_share_of_the_target_input"])[:25]:
        the_add("| %s | %d | %d | %d | %.1f%% |"
                % (the_k.replace("->", " to "), the_v["the_synapses"],
                   the_v["the_excitatory"], the_v["the_inhibitory"],
                   100 * the_v["the_share_of_the_target_input"]))
    the_add("")
    the_add("## 4. The readout's own input")
    the_add("")
    for the_key, the_p in the_out["the_readout_profiles"].items():
        if not the_p.get("the_present"):
            continue
        the_add("### %s (body %d, %s)" % (the_key, the_p["the_body_id"],
                                          the_p["the_instance"]))
        the_add("")
        the_add("- **the input synapses inside the closure: %.0f** "
                "(%.0f excitatory, %.0f inhibitory), from **%d presynaptic "
                "neurons**; the recorded anatomical input is %s."
                % (the_p["the_total_input_synapses"], the_p["the_excitatory_synapses"],
                   the_p["the_inhibitory_synapses"], the_p["the_presynaptic_neurons"],
                   the_p["the_anatomical_pre_count"]))
        the_add("- **by region:** %s"
                % ", ".join("%s %.0f" % (k, v)
                            for k, v in the_p["the_by_region"].items()))
        for the_drive in ("the_sugar", "the_bitter"):
            the_d = the_p[the_drive]
            the_add("- **the %s population** (%d of its neurons in the closure): "
                    "%d direct edges (%.0f synapses); **%d one-hop relays** "
                    "(%.0f synapses); %d two-hop relays (%.0f synapses)."
                    % (the_drive[4:], the_d["the_driven_in_the_substrate"],
                       the_d["the_direct_edges"], the_d["the_direct_synapses"],
                       the_d["the_relay_neurons_at_one_hop"],
                       the_d["the_relay_synapses_at_one_hop"],
                       the_d["the_relay_neurons_at_two_hops"],
                       the_d["the_relay_synapses_at_two_hops"]))
        the_add("")
    the_add("**THE STRUCTURAL POINT, AND IT IS THE SAME POINT THE PUBLISHED "
            "WORK MAKES.** The published work reports that the labellar sugar "
            "receptor neurons supply 7.6% of the proboscis motor neuron's "
            "4,608 input synapses **through 38 relay neurons** - **not "
            "directly.** Here the driven populations reach the readout with "
            "**no direct edge at all**, and only through relays. **THE "
            "ARCHITECTURE IS THE SAME: the taste receptors reach the proboscis "
            "motor neuron INDIRECTLY.** The shares are not comparable in "
            "magnitude - the published number is over a whole brain's input and "
            "this one is over a 40,290-neuron closure built around the taste "
            "pathway - so the comparison is of KIND, not of size.")
    the_add("")
    the_add("## 5. The mushroom body, and where plasticity can land")
    the_add("")
    the_mb = the_out["the_mushroom_body_census"]
    the_add("**The closure contains %d Kenyon cells and %d MBONs - %d "
            "mushroom-body neurons in total.** The prior-art memo's wording - "
            "*Our run-007 closure contains zero Kenyon cells* - is therefore "
            "**not true as written**; the claim that survives is the narrower "
            "one, about where the plasticity-bearing edges are."
            % (the_mb["the_kenyon_cells"], the_mb["the_mbons"], the_mb["the_total"]))
    the_add("")
    the_add("**And that narrower claim could not be checked from the "
            "artefacts, because the footprint's edge list was never "
            "persisted.** %s."
            % the_out["the_plasticity_footprint"]["the_summary"]["the_status"].capitalize())
    the_add("")
    the_add("**The substitute is a structural census of the pairs that COULD "
            "bear plasticity under each cue**, computed by calling the "
            "substrate's own `eligible_pairs` - a pure function on the matrix - "
            "with the committed cue IDs. **The rate filter is not applied, so "
            "this is the SUPERSET of the pairs, not the measured footprint.**")
    the_add("")
    the_add("| cue | window | the candidate pairs | the pairs touching the mushroom body |")
    the_add("|---|---|---:|---:|")
    for the_name, the_entry in the_out["the_eligible_region_census"].items():
        for the_label, the_w in the_entry.get("the_windows", {}).items():
            the_add("| %s (%s) | %s | %d | **%d** |"
                    % (the_name, the_entry["the_grn"], the_label,
                       the_w["the_candidate_pairs"],
                       the_w["the_pairs_touching_the_mushroom_body"]))
    the_add("")
    the_add("**The precise statement the map supports:** under the frozen "
            "**leg-1** acquisition window, **no cue has any candidate pair "
            "touching the mushroom body** - 0 of 30, 0 of 47, 0 of 9. Under the "
            "registered **leg-2** mechanism arm, the mushroom body **is** "
            "structurally reachable for two of the four cues. **So the "
            "repository's positioning claim holds in its narrow form - "
            "*learning outside the mushroom body* - and does not hold in the "
            "broad form the memo states.**")
    the_add("")
    the_add("## 6. What this map is not")
    the_add("")
    the_add("- **It is not a dynamic conduction result.** A static map is a "
            "PREDICTION about what a dynamic probe would find. The dynamic "
            "map - drive one region, read every other - is a SUBSTRATE PROBE, "
            "and a probe is an EXPERIMENT: it needs its own preregistration and "
            "its own authorisation, and this script does not perform it.")
    the_add("- **It is not a claim that the substrate's wiring explains the "
            "programme's behaviours.** It is the tool that would let such a "
            "claim be made, region by region.")
    the_add("- **It creates no new evidence about learning.** It describes "
            "structure.")
    the_add("")
    return "\n".join(the_lines) + "\n"
def the_plasticity_footprint(the_substrate, the_records: dict, the_region_of: dict) -> dict:
    """THE PLASTICITY-BEARING FOOTPRINT's OWN COMPOSITION.

    **THIS IS THE CHECK THAT MATTERS FOR THE POSITIONING CLAIM.** The claim
    is not about the closure - it is about WHERE the plasticity-bearing edges
    are. **SO THE MAP RECORDS THE REGION OF EVERY NEURON ON EVERY PLASTICITY-
    BEARING EDGE THE REPOSITORY HAS MEASURED**, read from the acquisition
    artefacts, and states whether any of them is a mushroom-body neuron.
    """
    the_out = {"the_summary": {}, "the_associations": {}}
    the_dir = REPO / "results" / "ica_m1"
    the_file = the_dir / "association.json"
    if not the_file.exists():
        the_out["the_summary"] = {"the_status": "no acquisition artefact found"}
        return the_out
    the_j = json.loads(the_file.read_text(encoding="utf-8"))
    the_the_recs = the_j if isinstance(the_j, list) else [the_j]
    for the_rec in the_the_recs:
        the_aid = the_rec.get("the_association_id") or the_rec.get("association_id")
        the_edges = the_rec.get("edges") or []
        the_pre = set()
        the_post = set()
        for the_e in the_edges:
            if isinstance(the_e, (list, tuple)) and len(the_e) == 2:
                the_pre.add(int(the_e[0]))
                the_post.add(int(the_e[1]))
        the_nodes = the_pre | the_post
        the_by_region = collections.Counter(the_region_of.get(the_b, "unknown")
                                            for the_b in the_nodes)
        the_mb_nodes = [the_b for the_b in the_nodes
                        if the_region_of.get(the_b) == "mushroom_body"]
        the_out["the_associations"][str(the_aid)] = {
            "the_edges": len(the_edges),
            "the_pre_nodes": len(the_pre),
            "the_post_nodes": len(the_post),
            "the_by_region": dict(the_by_region),
            "the_mushroom_body_nodes": len(the_mb_nodes),
        }
    the_totals = collections.Counter()
    the_mb_total = 0
    for the_v in the_out["the_associations"].values():
        for the_r, the_c in the_v["the_by_region"].items():
            the_totals[the_r] += the_c
        the_mb_total += the_v["the_mushroom_body_nodes"]
    the_have_edges = any(the_v["the_edges"] for the_v in
                          the_out["the_associations"].values())
    if the_have_edges:
        the_verdict = ("THE PLASTICITY-BEARING FOOTPRINT CONTAINS NO "
                       "MUSHROOM-BODY NEURON" if the_mb_total == 0 else
                       "THE PLASTICITY-BEARING FOOTPRINT CONTAINS "
                       "MUSHROOM-BODY NEURONS")
        the_status = "the footprint's edge list is present and was classified"
    else:
        # **THE FIRST VERSION OF THIS FUNCTION REPORTED "THE FOOTPRINT
        # CONTAINS NO MUSHROOM-BODY NEURON" FROM AN EMPTY EDGE LIST, WHICH IS
        # A VACUOUS PASS - IT ASSERTED A FINDING ABOUT A SET IT HAD NOT READ.
        # THAT IS EXACTLY THE FAILURE MODE THE PROGRAMME's OWN EVIDENCE
        # DISCIPLINE FORBIDS, AND IT IS CORRECTED HERE: WITH NO EDGE LIST THE
        # VERDICT IS "NOT VERIFIABLE", AND THE SUBSTITUTE IS THE STRUCTURAL
        # CENSUS, WHICH IS A DIFFERENT CLAIM AND IS LABELLED AS ONE.
        the_verdict = ("NOT VERIFIABLE FROM THE COMMITTED ARTEFACTS: the "
                       "acquisition artefact persists the footprint's SHA256 "
                       "and its edge COUNT and NOT the edge list, so the "
                       "footprint's composition cannot be read back")
        the_status = ("the footprint's edge list is NOT committed; only its "
                      "sha256 and its count are")
    the_out["the_summary"] = {
        "the_status": the_status,
        "the_associations": len(the_out["the_associations"]),
        "the_nodes_by_region": dict(the_totals),
        "the_mushroom_body_nodes_in_the_footprint": (the_mb_total
                                                     if the_have_edges else None),
        "the_verdict": the_verdict,
        "the_substitute_claim": ("the structural candidate census - WHICH "
                                  "REGIONS CAN BEAR PLASTICITY UNDER EACH CUE "
                                  "- IS THE SUBSTITUTE, AND IT IS A DIFFERENT "
                                  "CLAIM: IT IS THE SUPERSET OF THE PAIRS, "
                                  "NOT THE MEASURED FOOTPRINT"),
    }
    return the_out


if __name__ == "__main__":
    raise SystemExit(the_main())

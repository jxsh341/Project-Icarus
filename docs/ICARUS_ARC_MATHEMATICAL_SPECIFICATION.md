# ICARUS-ARC-01 Phase 1 — Mathematical Specification (ADSRM)

**Status:** specification for review. Internally consistent as written; no implementation yet. Baseline reference = frozen Icarus L1 (`V_CLIP`, cue→1-hop, eta=1e-4, w_max=766), unchanged by this module.

---

## 1. State variables

| Symbol | Domain | Meaning | Storage |
|---|---|---|---|
| `r_i(t)` | ≥ 0 | measured rate (Hz) of neuron i in trial t | input (existing `rates_hz`) |
| `x_i(t)` | [0, r_max] | filtered activity trace | dense over neurons seen active |
| `A_i(t)` | [0, A_cap] | Arc-inspired regulatory state (induction) | dense over neurons seen active |
| `E_ij(t)` | [0, E_cap] | synaptic eligibility trace | **sparse**, only cue→1-hop eligible pairs |
| `C_ij(t)` | [0, 1] | consolidation state (protection level) | sparse, same edge set |
| `M_ij(t)` | signed | consolidated Hebbian modification memory | sparse, same edge set |
| `g_j(t)` | [g_min, g_max] | postsynaptic homeostatic scaling | dense over scaled neurons |
| `w_ij` | signed | substrate weight (unchanged ownership) | existing CSR matrix |

Sparse storage is exact, not an approximation: outside the eligible-pair set the Hebbian update is identically zero, so `E = C = M = 0` there and no state is needed.

## 2. Update equations

### 2.1 Induction (per trial t)

```
x_i(t+1) = ρ_x · x_i(t) + (1 − ρ_x) · r_i(t)
A_i(t+1) = clamp( ρ_A · A_i(t) + α · max(0, x_i(t) − θ_A), 0, A_cap )
```

### 2.2 Eligibility (per trial, on eligible pairs only)

```
f(r_i, r_j) = (r_i · r_j) / (r_i · r_j + σ_E)        # saturating coincidence
E_ij(t+1) = clamp( ρ_E · E_ij(t) + f(r_i(t), r_j(t)), 0, E_cap )
```

`f` is compatible with the signed conventions because eligibility is computed from *rates* (non-negative), never from signed weights; sign enters only in `M`.

### 2.3 Consolidation (per trial)

```
C_ij(t+1) = clamp( ρ_C · C_ij(t)
                   + η_C · A_i(t) · E_ij(t) · (1 − C_ij(t))
                   − η_D · 1[contradictory coincidence] · C_ij(t),
                 0, 1 )
M_ij(t+1) = M_ij(t) + (C_ij(t) > C_thresh) · Δw^H_ij(t)
```

`Δw^H_ij` is produced by the existing rule only; the module never adds its own strengthening term. `M` accumulates the modification only once `C` exceeds threshold. Contradictory coincidence = nonzero rates on the pair with sign of coincidence opposing the sign of `M_ij`.

Protection used by downstream decay/interference:
```
κ_ij = κ_max · C_ij        (κ_max < 1; C already in [0,1], so κ ∈ [0, κ_max])
```

### 2.4 Homeostasis (per episode boundary, every N trials)

```
g_j(t+1) = clamp( g_j(t) · exp[ −η_S^class · (A_j(t) − A*) ], g_min, g_max )
w_ij^effective = g_j · w_ij        # postsynaptic scaling of incoming weights
```

`class ∈ {exc, inh}` selected per target's known sign class; edges of unknown class are not scaled. `g > 0` always ⇒ sign preserved; zero weights stay zero.

## 3. Update ordering and timescales

Per trial: **activity r → x, A → (existing Hebbian Δw^H) → f, E → C, M**.  
Per episode boundary (N trials): **g** only.  
Rationale: Hebbian is fast (per trial), consolidation is per-trial but integrates over ρ_C ≫ per-trial scale, homeostasis is slow (per episode). The three mechanisms deliberately do **not** share an update frequency; this separation is a testable hypothesis, not an assumption.

## 4. Stability constraints (provable bounds)

| State | Bound | Why |
|---|---|---|
| `x` | [0, r_max] | convex combination |
| `A` | [0, A_cap] | hard clamp; steady-state ≤ α·max(0, r_max−θ_A)/(1−ρ_A) |
| `E` | [0, E_cap] | clamp; f ∈ [0,1) |
| `C` | [0, 1] | clamp; saturating growth `(1−C)` term prevents runaway |
| `κ` | [0, κ_max<1] | no fully frozen synapse |
| `g` | [g_min, g_max] | clamp; strictly positive ⇒ sign preservation |
| `M` | |M| ≤ w_max per edge (same cap as the rule that produced Δw) | consistency with w_max |

All decays ρ ∈ (0,1). No internal RNG anywhere → deterministic by construction.

## 5. Signed-weight treatment

- `E`, `C`, `A`, `g` are computed from non-negative rates/states only.
- `M` is signed and capped by `w_max`; it never enters `w` directly.
- `g` multiplies incoming weights strictly positively: excitatory cannot become inhibitory or vice versa; V_CLIP zero-crossing semantics are unaffected because the module does not write `w`.
- Topology is never altered (no edges added/removed).

## 6. Consolidation semantics (the WP's required questions, frozen answers)

1. `C` protects the *modification memory* `M`, not the original weight.
2. Competing modifications: opposite-signed coincidence deconsolidates (η_D path).
3. Contradictory activity on a consolidated synapse: graded deconsolidation, never instant erasure.
4. Protection ≠ blanket learning slowdown: κ applies only where C > C_thresh; Experiment C must show task-B acquisition intact.
5. No irreversible freezing: κ_max < 1 and the η_D path.
6. Eligibility without induction: `A_i = 0` below θ_A ⇒ C cannot grow ⇒ incidental coincidence is never consolidated.

## 7. Homeostatic semantics

Postsynaptic incoming-weight scaling, slow (episode-boundary), sign-class-aware, bounded. It regulates *effective* drive, not the stored association: retrieval is evaluated against `w^eff`, so a successful homeostasis result requires both bounded activity **and** surviving retrieval (Experiment D).

## 8. Parameters

| Parameter | Meaning | Default | Valid range | Justification |
|---|---|---|---|---|
| ρ_x | activity-trace persistence | 0.8 /trial | (0,1) | ~5-trial memory |
| ρ_A | regulatory-state persistence | 0.95 /trial | (0,1) | slower than x |
| α | induction strength | 0.1 | (0,1] | keeps A_cap reachable in ~10 active trials |
| θ_A | activity threshold (Hz) | 5.0 | [0, r_max] | above spontaneous rate guard (5.0) |
| A_cap | regulatory-state cap | 10.0 | >0 | bound only |
| ρ_E | eligibility persistence | 0.9 /trial | (0,1) | ~10-trial eligibility |
| σ_E | coincidence saturation | 100.0 | >0 | Hz² scale |
| E_cap | eligibility cap | 2.0 | >0 | bound only |
| ρ_C | consolidation persistence | 0.99 /trial | (0,1) | slowest per-trial state |
| η_C | consolidation strength | 0.05 | (0,1) | C reaches threshold in ~10 eligible trials |
| η_D | deconsolidation rate | 0.1 | (0,1) | contradiction faster than consolidation |
| C_thresh | protection onset | 0.3 | (0,1) | mid-range |
| κ_max | max protection | 0.9 | [0,1) | hard anti-freeze bound |
| A* | target regulatory state | 2.0 | [0, A_cap] | 20% of cap |
| η_S^exc / η_S^inh | scaling rates | 0.02 / 0.005 | (0,0.1] | inhibitory tighter |
| g_min / g_max | scaling bounds | 0.5 / 2.0 | 0 < g_min ≤ 1 ≤ g_max | bounded compensation |
| N | homeostasis period | 5 trials | ≥1 | episode boundary |

**Defaults are chosen by stability analysis, not claimed as biological constants.** Sensitivity analysis over (θ_A, ρ_A, η_S) is a required Phase 4 output; oscillation boundary of the A-coupled loop is Q4 of the scientific-basis doc.

## 9. Alternative formulations considered (and rejected for v1)

- **Presynaptic scaling:** rejected — inconsistent with receptor-trafficking intuition and changes drive semantics.
- **C as a second additive weight:** rejected — duplicates the potentiative-only failure mode and violates "no additional strengthening".
- **Per-step homeostasis:** rejected — destroys the fast/slow separation under test.
- **Full dense E/C over all 336,245 edges:** rejected — unnecessary; sparse over eligible pairs is exact.
- **Separate exc/inh induction traces:** rejected — sign-agnostic trace suffices; sign matters only for homeostasis.

## 10. Numerical-integrity and equivalence requirements (binding for Phase 3)

- Module disabled ⇒ bit-identical results to baseline Icarus (no shared state writes).
- Deterministic per (seed, input) with zero internal randomness.
- No NaN/Inf under prolonged/zero/alternating activity; reset returns all states to zero/one as appropriate.
- Checkpoint of Arc state is a **separate document**; the existing Icarus checkpoint format is untouched.
- Any numerical tolerance used in equivalence testing must be declared **before** the test.

## 11. What this specification deliberately does not do

No production integration, no new experiments authorized, no claims of biological Arc reproduction, no claims of memory/cognition from state changes alone, no modification of frozen baselines (SiR-ICE, R1–R4) or of the Hebbian rule's semantics.

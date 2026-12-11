# ICARUS-ARC-01 Phase 1 — Mathematical Specification (ADSRM), v1.1

**Status:** revised specification responding to review "APPROVED WITH CONDITIONS". v1.1 changes, against the three review conditions:

- **Condition A (M-vs-w algebra):** new §2.3/§2.5 make `M` a *bookkeeping record*, never a component of `w_eff`; full reconciliation with subsequent Hebbian updates and clipping is defined, with invariants I1–I4.
- **Condition B (shared homeostatic target):** §5 now proves the shared-`A*` equilibrium is E/I-neutral and bounds the transient imbalance; per-class targets were considered and rejected (they would *design in* an imbalance).
- **Condition C (complete-system no-freeze):** new §7 gives the proof with a quantitative worst-case equilibrium bound, not just `κ_max < 1`.

v1.0 sections on eligibility (approved), deterministic ordering (approved), and state inventory are unchanged in substance.

---

## 1. State variables

| Symbol | Domain | Meaning | Storage |
|---|---|---|---|
| `r_i(t)` | ≥ 0 | measured rate (Hz) of neuron i in trial t | input (existing `rates_hz`) |
| `x_i(t)` | [0, r_max] | filtered activity trace | dense over neurons seen active |
| `A_i(t)` | [0, A_cap] | Arc-inspired regulatory state (induction) | dense over neurons seen active |
| `E_ij(t)` | [0, E_cap] | synaptic eligibility trace | **sparse**, only cue→1-hop eligible pairs |
| `C_ij(t)` | [0, 1] | consolidation state (protection level) | sparse, same edge set |
| `M_ij(t)` | signed | **bookkeeping record** of the consolidated Hebbian modification | sparse, same edge set |
| `g_j(t)` | [g_min, g_max] | postsynaptic homeostatic scaling | dense over scaled neurons |
| `w_ij` | signed | **the single weight of record** (existing CSR) | existing CSR matrix |

Sparse storage is exact: outside `eligible_pairs`, `Δw^H ≡ 0`, so `E = C = M = 0` there.

---

## 2. Update equations

### 2.1 Induction (per trial t) — unchanged from v1.0

```
x_i(t+1) = ρ_x · x_i(t) + (1 − ρ_x) · r_i(t)
A_i(t+1) = clamp( ρ_A · A_i(t) + α · max(0, x_i(t) − θ_A), 0, A_cap )
```

### 2.2 Eligibility (per trial, on eligible pairs only) — approved, unchanged

```
f(r_i, r_j) = (r_i · r_j) / (r_i · r_j + σ_E)
E_ij(t+1) = clamp( ρ_E · E_ij(t) + f(r_i(t), r_j(t)), 0, E_cap )
```

`f` is compatible with the signed conventions because eligibility is computed from *rates* (non-negative), never from signed weights; sign enters only in `M`.

### 2.3 Consolidation (per trial) — REVISED (Condition A)

```
C_ij(t+1) = clamp( ρ_C · C_ij(t)
                   + η_C · A_i(t) · E_ij(t) · (1 − C_ij(t))
                   − η_D · 1[contradictory coincidence] · C_ij(t),
                 0, 1 )
κ_ij = κ_max · C_ij        (κ_max = 0.9 < 1)
```

`M_ij` is updated **only from applied Hebbian modifications** (see §2.5), never independently:

```
M_ij(t+1) = Reconcile( M_ij(t) + 1[C_ij(t) > C_thresh] · Δw^applied_ij(t) )
```

where `Reconcile` enforces the invariants of §2.5.3. Contradictory coincidence = nonzero rates on the pair with sign of coincidence opposing the sign of `M_ij`.

### 2.4 Homeostasis (per episode boundary, every N trials) — semantics unchanged, justification in §5

```
g_j(t+1) = clamp( g_j(t) · exp[ −η_S^class · (A_j(t) − A*) ], g_min, g_max )
```

`class ∈ {exc, inh}` selected per target's known sign class; edges of unknown class are not scaled. `g > 0` always ⇒ sign preserved; zero weights stay zero.

### 2.5 The `M`-versus-`w` algebra (Condition A, complete)

**A. Representation — `M` is never a weight.** The effective weight is

```
w_ij^eff = g_j · w_ij
```

and nothing else. `M_ij` **does not appear in `w_eff`**. It is a bookkeeping record of the consolidated portion of the modification that *already resides in `w`* (put there by the existing Hebbian rule at acquisition time). There is exactly one weight of record; there is no second, partially independent weight system, and no double-counting is possible because `M` is never summed into anything the network reads.

**B. Subsequent Hebbian updates on a consolidated edge.** Let `Δw^H_ij(t)` be the update the existing rule would apply (computed exactly as in baseline Icarus, from `eligible_pairs` and `V_CLIP`). Arc can only **attenuate**, never amplify, and only against interference:

```
same sign as M (reinforcement):    Δw^applied = Δw^H                      (unattenuated)
opposite sign to M (interference): Δw^applied = (1 − κ_ij) · Δw^H        (κ ∈ [0, 0.9])
no M / C ≤ C_thresh:                Δw^applied = Δw^H                      (unattenuated)
```

The attenuated update is then written to `w` **through the existing V_CLIP path**, including its zero-crossing freeze. Arc never writes `w` directly and never routes around the potentiation rules: the factor `(1 − κ) ∈ [0.1, 1]` can only reduce an update, reinforcement is untouched, and unconsolidated edges are bit-identical to baseline.

**C. Weight clipping and reconciliation invariants.** After every write, `Reconcile` enforces:

```
I1 (no phantom memory):      |M_ij| ≤ |w_ij − w_ij^pristine|
I2 (cap consistency):        |M_ij| ≤ w_max
I3 (no double counting):     M records only Δw^applied actually written to w (post-attenuation, post-clip)
I4 (sign consistency):       sign(M_ij) = sign(w_ij − w_ij^pristine) whenever M_ij ≠ 0
```

Consequences:
- **Clipping (`|w| = w_max`, further same-sign `Δw^H`):** V_CLIP writes nothing new (or only up to the cap); `M` receives only what was actually written — the clipped excess is recorded nowhere. `M` cannot retain a modification the weight does not represent.
- **Opposite-signed update reduces `|w − w^pristine|` below `|M|`:** `M` is projected down, `M ← sign(M)·|w − w^pristine|`. Consolidation memory shrinks with the weight it describes.
- **V_CLIP bypass is impossible:** all writes go through V_CLIP; `M` is downstream bookkeeping of the written result.
- **No indefinite prevention of adaptation:** κ decays with C (ρ_C < 1, and C needs `A·E` to be sustained), so in the absence of continued activity attenuation returns to 1 (full learning rate); contradictory coincidence actively deconsolidates via `η_D`. Protection is a *temporary, activity-maintained* bias, not a lock.

## 3. Update ordering and timescales — approved, unchanged

Per trial: **activity r → x, A → (existing Hebbian Δw^H, attenuated per §2.5B and written via V_CLIP) → f, E → C, M (Reconciled)**.
Per episode boundary (N trials): **g** only.
Hebbian is fast, consolidation integrates slowly (ρ_C), homeostasis is episode-slow. The three mechanisms do not share an update frequency; this separation is a testable hypothesis.

## 4. Stability constraints (provable bounds)

| State | Bound | Why |
|---|---|---|
| `x` | [0, r_max] | convex combination |
| `A` | [0, A_cap] | hard clamp; steady state ≤ α·max(0, r_max−θ_A)/(1−ρ_A) |
| `E` | [0, E_cap] | clamp; f ∈ [0,1) |
| `C` | [0, 1] | clamp; saturating `(1−C)` growth |
| `κ` | [0, κ_max<1]; tighter: ≤ 0.891 at worst-case equilibrium (§7) | anti-freeze |
| `g` | [g_min, g_max] = [0.5, 2.0] | clamp; strictly positive |
| `M` | |M| ≤ min(w_max, |w − w^pristine|) | invariants I1–I2 |
| attenuation factor | [1 − κ_max, 1] = [0.1, 1] | §2.5B |

All decays ρ ∈ (0,1). No internal RNG → deterministic by construction.

## 5. Shared homeostatic target — justification (Condition B)

**Decision: retain the shared `A*`.**

1. **Equilibrium is E/I-neutral by construction.** The only fixed point of the `g`-update is `A_j = A*` (for any `η_S^class > 0`). At equilibrium, `g` stops changing for every neuron, excitatory and inhibitory alike — the different rates change only the *approach path*, not the fixed point. There is therefore no persistent, rate-induced E/I imbalance at equilibrium.
2. **Separate targets would design in an imbalance.** If `A*_exc ≠ A*_inh`, the two classes would be driven to *different* equilibrium regulatory states, i.e. a deliberately unbalanced operating point — the opposite of the reviewer's concern. A shared target is the E/I-neutral choice, and it avoids two new parameters.
3. **Transient imbalance is bounded.** Between episodes, the exc/inh scaling ratio is confined to `[g_min/g_max, g_max/g_min] = [0.25, 4]` by the clamps, and the approach-speed ratio is bounded by `η_S^exc/η_S^inh = 4`. Neither can grow without bound.
4. **Measurement obligation (not assumption).** The fixed-point argument does not exclude oscillation or noise-driven imbalance away from equilibrium. Phase 4 Experiment D must therefore record, per episode: excitatory and inhibitory effective-weight mass, the E/I ratio time series, population firing-rate distribution, and retrieval before/after scaling. A result is accepted only if the E/I ratio stays inside a preregistered band AND retrieval survives — the balance is measured, never assumed safe.

Signed-weight treatment (unchanged): `E`, `C`, `A`, `g` computed from non-negative rates/states only; `M` signed, capped by `w_max`, never enters `w`; `g` strictly positive ⇒ excitatory cannot become inhibitory or vice versa; V_CLIP zero-crossing semantics unaffected because the module does not write `w`; topology never altered.

## 6. Consolidation semantics (the WP's required questions, frozen answers)

1. `C` protects the modification *recorded in* `M`, which describes a modification already in `w`.
2. Competing modifications: opposite-signed coincidence deconsolidates (`η_D` path).
3. Contradictory activity on a consolidated synapse: graded deconsolidation, never instant erasure.
4. Protection ≠ blanket slowdown: attenuation applies only to opposite-signed updates on edges with `C > C_thresh`; reinforcement and unconsolidated edges are baseline-identical. Experiment C must show task-B acquisition intact.
5. No irreversible freezing: see the complete proof in §7.
6. Eligibility without induction: `A_i = 0` below `θ_A` ⇒ `C` cannot grow ⇒ incidental coincidence is never consolidated.

## 7. Complete-system no-freeze proof (Condition C)

**Claim:** for every eligible edge, in every reachable state, there exists a legitimate future activity pattern that produces a non-zero applied weight modification. No synapse can become permanently or effectively frozen.

**Proof.**

(i) *Attenuation is bounded away from zero.* By §2.5B the interference attenuation factor is `1 − κ ≥ 1 − κ_max = 0.1 > 0`; reinforcement and unconsolidated updates are unattenuated (factor 1). So no state makes the applied update identically zero for nonzero `Δw^H`.

(ii) *C has no fixed point at 1.* At equilibrium without contradiction, `C = ρ_C·C + η_C·A·E·(1−C)`. Writing `K = η_C·A·E/(1−ρ_C)` gives `C* = K/(1+K)`. With the global caps, `K ≤ η_C·A_cap·E_cap/(1−ρ_C) = 0.05·10·2/0.01 = 100`, hence `C* ≤ 100/101 ≈ 0.9901` and the worst-case *equilibrium* protection is `κ ≤ 0.9 · 0.9901 ≈ 0.891`, giving attenuation ≥ 0.109 even in the worst sustained-activity equilibrium. **Erratum v1.1.1 (caught by prototype test):** the earlier sentence "transiently C ≤ 1 only in the limit, never attained" was WRONG for large `G = η_C·A·E`: the update `C' = ρ_C·C + G·(1−C)` can overshoot to the clamp value 1.0 transiently (from C=0, one step gives C'=G≥1). This does not affect the no-freeze guarantee: attenuation is bounded below by `1 − κ_max = 0.1 > 0` at *every* state including C=1, and the trajectory converges to `C* = 0.9901` (contraction ratio `|ρ_C − G| = 0.01`), verified by 2000-trial maximum-activity execution. The equilibrium bound and the hard floor both hold; the incorrect transient sentence is withdrawn.

(iii) *Sustained protection requires sustained activity.* If activity ceases, `x → 0` (ρ_x < 1), then `A → 0` (ρ_A < 1) and `E → 0` (ρ_E < 1), so `C → 0` (ρ_C < 1) and attenuation → 1. Any consolidated edge returns to full learning rate in finite time to within any ε.

(iv) *Contradiction actively opens the route.* Opposite-signed coincidence engages `η_D`, strictly decreasing `C` whenever `C > 0`, while the opposite-signed Hebbian update still passes at ≥ 10% strength (i). After deconsolidation below `C_thresh`, updates are unattenuated.

(v) *Clipping caps magnitude, not adaptability.* At `|w| = w_max`, same-sign updates are clipped (baseline semantics), but opposite-signed updates reduce `|w|` and are admitted by V_CLIP; the reconciliation invariant I1 shrinks `M` accordingly, so the consolidated record can never hold an edge at the cap.

(vi) *Homeostasis cannot zero a weight.* `g ≥ g_min = 0.5 > 0`, so `w^eff = 0` iff `w = 0`.

Therefore every eligible edge retains a non-zero route for legitimate future modification in all reachable states. ∎

## 8. Parameters

| Parameter | Meaning | Default | Valid range | Justification |
|---|---|---|---|---|
| ρ_x | activity-trace persistence | 0.8 /trial | (0,1) | ~5-trial memory |
| ρ_A | regulatory-state persistence | 0.95 /trial | (0,1) | slower than x |
| α | induction strength | 0.1 | (0,1] | A_cap reachable in ~10 active trials |
| θ_A | activity threshold (Hz) | 5.0 | [0, r_max] | above spontaneous-rate guard (5.0) |
| A_cap | regulatory-state cap | 10.0 | >0 | bound only |
| ρ_E | eligibility persistence | 0.9 /trial | (0,1) | ~10-trial eligibility |
| σ_E | coincidence saturation | 100.0 | >0 | Hz² scale |
| E_cap | eligibility cap | 2.0 | >0 | bound only |
| ρ_C | consolidation persistence | 0.99 /trial | (0,1) | slowest per-trial state |
| η_C | consolidation strength | 0.05 | (0,1) | threshold in ~10 eligible trials |
| η_D | deconsolidation rate | 0.1 | (0,1) | contradiction faster than consolidation |
| C_thresh | protection onset | 0.3 | (0,1) | mid-range |
| κ_max | max protection | 0.9 | [0,1) | hard anti-freeze bound (proof §7) |
| A* | target regulatory state (shared) | 2.0 | [0, A_cap] | E/I-neutral equilibrium (§5) |
| η_S^exc / η_S^inh | scaling rates | 0.02 / 0.005 | (0,0.1] | inhibitory tighter |
| g_min / g_max | scaling bounds | 0.5 / 2.0 | 0 < g_min ≤ 1 ≤ g_max | bounded compensation |
| N | homeostasis period | 5 trials | ≥1 | episode boundary |

**Defaults are chosen by stability analysis, not claimed as biological constants.** Sensitivity analysis over (θ_A, ρ_A, η_S) and the oscillation boundary of the A-coupled loop remain required Phase 4 outputs.

## 9. Alternative formulations considered (and rejected for v1)

- **Presynaptic scaling** — changes drive semantics; rejected.
- **C or M as an additive second weight (`w_eff = w + M`)** — rejected explicitly in v1.1: double-counting and a parallel weight system; `M` is bookkeeping only.
- **Per-step homeostasis** — destroys the fast/slow separation under test.
- **Separate E/I homeostatic targets** — rejected in v1.1 (Condition B): designs in an equilibrium imbalance and adds parameters.
- **Dense E/C over all 336,245 edges** — unnecessary; sparse over eligible pairs is exact.
- **Separate exc/inh induction traces** — sign-agnostic trace suffices.

## 10. Numerical-integrity and equivalence requirements (binding for Phase 3)

- Module disabled ⇒ bit-identical results to baseline Icarus (no shared state writes; attenuation path inert).
- Deterministic per (seed, input), zero internal randomness.
- No NaN/Inf under prolonged/zero/alternating activity; reset returns all states to zero/one as appropriate.
- Arc state checkpoints are a **separate document**; the existing Icarus checkpoint format is untouched.
- Invariants I1–I4 are asserted after every write in the Phase 3 test suite.
- Any numerical tolerance used in equivalence testing is declared **before** the test.

## 11. What this specification deliberately does not do

No production integration, no new experiments authorized, no claims of biological Arc reproduction, no claims of memory/cognition from state changes alone, no modification of frozen baselines (SiR-ICE, R1–R4) or of the Hebbian rule's semantics.

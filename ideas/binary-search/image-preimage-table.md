# Image / Preimage table for monotone parametric families

For a monotone `f : Λ → Y` (with both totally ordered), here's the formal table:

| | **Image / forward** (`f`) | **Preimage / inverse** (`f⁻¹`) |
|---|---|---|
| **Point** | `f(λ)` for `λ ∈ Λ` <br> *Returns:* `y ∈ Y` <br> **Direct evaluation** | `f⁻¹(y)` for `y ∈ Y` <br> *Returns:* `{λ ∈ Λ : f(λ) = y} ⊆ Λ` <br> *Or via Galois adjoint:* `f_lo(y) = min{λ : f(λ) ≥ y}` <br> **Binary search / parametric search** |
| **Range** | `f([a, b])` for `[a, b] ⊆ Λ` <br> *Returns:* `{f(λ) : λ ∈ [a, b]} ⊆ Y`, typically summarized via aggregator `A` (sum, count, max, min, ⋅⋅⋅) yielding a single `y ∈ Y`. <br> **Sweep / sliding window / inclusion-exclusion / prefix sum** | `f⁻¹([y₁, y₂])` for `[y₁, y₂] ⊆ Y` <br> *Returns:* `{λ ∈ Λ : f(λ) ∈ [y₁, y₂]} ⊆ Λ`, an interval `[f_lo(y₁), f_hi(y₂)]` (under adjoint conventions). <br> **Two binary searches** |

## Notation conventions

- `f(S) := {f(λ) : λ ∈ S}` for `S ⊆ Λ` — standard image.
- `f⁻¹(T) := {λ ∈ Λ : f(λ) ∈ T}` for `T ⊆ Y` — standard preimage.
- For monotone `f`:
  - The image of an interval is contained in an interval: `f([a, b]) ⊆ [f(a), f(b)]`, with equality only when `f` is onto that interval; for discrete `Y` it is in general the proper subset `{f(λ) : a ≤ λ ≤ b}`. (Contrast the next line: the preimage of an interval genuinely *is* an interval.)
  - The preimage of an interval is an interval (or empty): `f⁻¹([y₁, y₂]) = [f_lo(y₁), f_hi(y₂)]`.
- **Galois adjoints** of a monotone non-decreasing `f` (with `f_lo` / `f_hi` rendering cleanly in browsers):
  - **Lower adjoint** (`bisect_left`-style): `f_lo(y) := min{λ ∈ Λ : f(λ) ≥ y}`
  - **Upper adjoint** (`bisect_right`-style): `f_hi(y) := max{λ ∈ Λ : f(λ) ≤ y}`
  - These satisfy the Galois connection `f(λ) ≥ y ⟺ λ ≥ f_lo(y)`, the order-theoretic identity that pins down which value the search returns (proved below).

## Proof of the Galois connection

**Theorem.** Let `(Λ, ≤)` and `(Y, ≤)` be totally ordered sets. Assume `Λ` has the property that every non-empty subset bounded below has a minimum (this holds for any finite or well-ordered `Λ`, including the integer ranges used in algorithms). Let `f : Λ → Y` be monotone non-decreasing, and define

```
f_lo(y) := min{λ ∈ Λ : f(λ) ≥ y}
```

(with the convention `min ∅ := +∞`, treating the empty set as having no upper bound on possible λ's).

Then for all `λ ∈ Λ` and all `y ∈ Y` such that the defining set is non-empty:

```
f(λ) ≥ y   ⟺   λ ≥ f_lo(y).
```

**Proof.**

(⇒) Assume `f(λ) ≥ y`. Then `λ` belongs to the set `S(y) := {λ' ∈ Λ : f(λ') ≥ y}`. In particular, `S(y)` is non-empty, so by the well-foundedness assumption it has a minimum element, which is `f_lo(y)` by definition. Since `λ ∈ S(y)`, we have `λ ≥ min S(y) = f_lo(y)`.

(⇐) Assume `λ ≥ f_lo(y)`. By definition of `f_lo`, the value `f_lo(y)` itself lies in `S(y)`, so `f(f_lo(y)) ≥ y`. Since `f` is monotone non-decreasing and `λ ≥ f_lo(y)`, we have `f(λ) ≥ f(f_lo(y)) ≥ y`.

Both directions established, so `f(λ) ≥ y ⟺ λ ≥ f_lo(y)`. ∎

**Dual.** The same proof, with inequalities flipped, establishes the upper-adjoint version:

```
f(λ) ≤ y   ⟺   λ ≤ f_hi(y),     where f_hi(y) := max{λ : f(λ) ≤ y}.
```

The dual additionally needs that every non-empty subset bounded above has a maximum, so `max{λ : f(λ) ≤ y}` is attained. Both hold on any finite chain; a well-ordered infinite chain such as `ℕ` satisfies the min-side but not the max-side.

## Proof that `(f_lo, f)` is a Galois connection

The bi-implication above isn't *just* a useful identity — it's exactly the defining property of a (covariant, monotone) **Galois connection** in the order-theoretic sense. Let me make that precise.

**Definition.** A **(monotone) Galois connection** between posets `(P, ≤_P)` and `(Q, ≤_Q)` is a pair of order-preserving maps `(L : P → Q, R : Q → P)` such that for all `p ∈ P` and `q ∈ Q`,

```
L(p) ≤_Q q   ⟺   p ≤_P R(q).
```

`L` is called the **lower (left) adjoint** and `R` is called the **upper (right) adjoint**.

**Theorem.** Let `f : Λ → Y` be a monotone non-decreasing map between totally ordered sets, with `Λ` well-founded enough for `f_lo(y) := min{λ ∈ Λ : f(λ) ≥ y}` to be defined for all `y ∈ Y` such that `{λ : f(λ) ≥ y}` is non-empty. Then the pair

```
(L, R)  =  (f_lo : Y → Λ,  f : Λ → Y)
```

is a Galois connection. That is:

1. **Both maps are order-preserving.**
2. **The defining bi-implication holds:** `f_lo(y) ≤_Λ λ  ⟺  y ≤_Y f(λ)`.

**Proof.**

**(1) Order-preservation.**

`f` is monotone non-decreasing by assumption.

For `f_lo`: suppose `y_1 ≤_Y y_2`. Then `{λ : f(λ) ≥ y_2} ⊆ {λ : f(λ) ≥ y_1}` (a set with a stronger constraint is smaller). Therefore the minimum of the smaller set is at least the minimum of the larger set: `f_lo(y_1) ≤_Λ f_lo(y_2)`. So `f_lo` is order-preserving.

**(2) Defining bi-implication.**

This is the same content as the bi-implication proved above, just rewritten in `≤` form:

`f_lo(y) ≤_Λ λ  ⟺  λ ≥_Λ f_lo(y)  ⟺  f(λ) ≥_Y y  ⟺  y ≤_Y f(λ)`.

The middle equivalence is the bi-implication we proved earlier; the outer two are just `≤` ↔ `≥` rewrites. ∎

**Consequences (round-trip / unit-counit inequalities).**

Once a pair `(L, R)` satisfies the defining bi-implication, several standard properties follow automatically. For our `(f_lo, f)`:

**Unit (inflation):** `y ≤_Y f(f_lo(y))` for all `y` with `f_lo(y)` defined.

*Proof:* Set `λ := f_lo(y)` in the bi-implication. The left side `f_lo(y) ≤_Λ f_lo(y)` is trivially true. Therefore the right side holds: `y ≤_Y f(f_lo(y))`. ∎

**Counit (deflation):** `f_lo(f(λ)) ≤_Λ λ` for all `λ ∈ Λ`.

*Proof:* Set `y := f(λ)` in the bi-implication. The right side `f(λ) ≤_Y f(λ)` is trivially true. Therefore the left side holds: `f_lo(f(λ)) ≤_Λ λ`. ∎

**Idempotence (round-trip stability):** `f_lo ∘ f ∘ f_lo = f_lo` and `f ∘ f_lo ∘ f = f` (where defined).

*Proof:* Apply unit and counit to compose. From counit `f_lo(f(λ)) ≤ λ`, applying `f`: `f(f_lo(f(λ))) ≤ f(λ)`. From unit (with `y = f(λ)`): `f(λ) ≤ f(f_lo(f(λ)))`. Combining: `f(f_lo(f(λ))) = f(λ)`, i.e., `f ∘ f_lo ∘ f = f`. The other identity follows symmetrically. ∎

These three properties (defining bi-implication, unit, counit) are the order-theoretic content of "Galois connection." The bi-implication implies the unit and counit (as shown); conversely, the unit and counit together imply the bi-implication. Either pair of facts characterizes the adjunction.

**Dual.** The same construction with inequalities flipped shows that `(f, f_hi)` is *also* a Galois connection (in the same direction):

```
f(λ) ≤_Y y   ⟺   λ ≤_Λ f_hi(y),     f_hi(y) := max{λ : f(λ) ≤ y}.
```

Here `f` is the lower adjoint and `f_hi` is the upper adjoint. So `f` participates in **two** Galois connections — once as the upper adjoint of `f_lo`, and once as the lower adjoint of `f_hi`.

## The adjoint triple

In standard turnstile notation `L ⊣ R` ("L is left adjoint to R"), the two Galois connections compose into an **adjoint triple**:

```
f_lo ⊣ f ⊣ f_hi
```

That is: `f_lo` is left adjoint to `f`, and `f` is left adjoint to `f_hi`. The middle map `f` is simultaneously a right adjoint (to `f_lo`) and a left adjoint (to `f_hi`).

| Pairing | Lower / left | Upper / right | Bi-implication |
|---|---|---|---|
| `f_lo ⊣ f` | `f_lo : Y → Λ` | `f : Λ → Y` | `f_lo(y) ≤_Λ λ  ⟺  y ≤_Y f(λ)` |
| `f ⊣ f_hi` | `f : Λ → Y` | `f_hi : Y → Λ` | `f(λ) ≤_Y y  ⟺  λ ≤_Λ f_hi(y)` |

`f_lo` is always lower; `f_hi` is always upper; `f` swaps roles between the two adjunctions.

### Why an adjoint triple is structurally special

In any adjoint triple `L ⊣ M ⊣ R`, the middle map `M` is doubly distinguished:

- As a **right adjoint** of `L`, `M` preserves all meets (in poset terms, `min`).
- As a **left adjoint** of `R`, `M` preserves all joins (in poset terms, `max`).

So `M` preserves *both* meets and joins. On a chain this has real content only for *infinite* meets and joins (suprema / infima): every monotone map already preserves finite `min` / `max`, so on a finite chain the condition is automatic and adds nothing. For infinite chains it says `f` has no jumps — it is a homomorphism of complete chains.

### Verifying the meet/join preservation for our maps

A standard fact: **right adjoints preserve meets**, **left adjoints preserve joins**. For our maps these reduce to:

**`f_hi` preserves meets** (it's a right adjoint of `f`):

```
f_hi(min(y₁, y₂)) = max{λ : f(λ) ≤ min(y₁, y₂)}
                  = max{λ : f(λ) ≤ y₁ ∧ f(λ) ≤ y₂}
                  = min(f_hi(y₁), f_hi(y₂))   ✓
```

**`f_lo` preserves joins** (it's a left adjoint of `f`):

```
f_lo(max(y₁, y₂)) = min{λ : f(λ) ≥ max(y₁, y₂)}
                  = min{λ : f(λ) ≥ y₁ ∧ f(λ) ≥ y₂}
                  = max(f_lo(y₁), f_lo(y₂))   ✓
```

**`f` preserves both meets and joins** (it's the middle of the triple):

```
f(min(λ₁, λ₂)) = min(f(λ₁), f(λ₂))   ✓   (by monotonicity)
f(max(λ₁, λ₂)) = max(f(λ₁), f(λ₂))   ✓   (by monotonicity)
```

This is the algebraic content of "`f` is a complete-lattice homomorphism between chains" — exactly what makes the adjoint triple possible.

### Mnemonic for which is which

If you ever forget the names:

- **Lower adjoints "round up" relative to a target.** `f_lo(y)` is the smallest `λ` with `f(λ) ≥ y` — it rounds `y` up to the next achievable image-value. Lower in `Λ`-space, "rounds up" in `Y`-space.
- **Upper adjoints "round down" relative to a target.** `f_hi(y)` is the largest `λ` with `f(λ) ≤ y` — it rounds `y` down to the previous achievable image-value. Upper in `Λ`-space, "rounds down" in `Y`-space.

The names "lower" and "upper" refer to position in `Λ` (both maps have codomain `Λ`), not to which side of `y` they round to. That mismatch is the most common source of confusion.

## Why this matters

The Galois adjunction is what pins down *which value* binary search computes. The bi-implication says: "the predicate `f(λ) ≥ y` is monotone in `λ`, and its transition point is exactly `f_lo(y)`." The unit and counit say: `f_lo(y)` rounds `y` up to a value `f` actually attains, and `f` then maps it back to a `y'` with `y' ≥ y` (so the round-trip overshoots when `y` isn't in the image of `f`, but is exact when it is). These are the algebraic invariants that characterize the *result* the search returns.

Recognizing the adjoint triple `f_lo ⊣ f ⊣ f_hi` gives a clean way to talk about all of `bisect_left`, direct evaluation, and `bisect_right` as members of one structured triple — and it names which adjoint each version of binary search computes. They're querying different adjoints of the same `f`.

## Categorical perspective: where are the functors?

The order-theoretic story above is a special case of a categorical adjunction. The connection makes the bookkeeping uniform with the rest of category theory.

### Posets as thin categories

Every poset `(P, ≤)` is a **thin category** (preorder category):

- Objects of the category: elements of `P`.
- Morphisms `p → q`: exactly one if `p ≤ q`, zero otherwise. So `Hom(p, q)` is either a singleton or empty.
- Composition: forced by transitivity of `≤`.
- Identity morphisms: present because `p ≤ p`.

### Monotone maps as functors

A **functor** `F : C → D` between thin categories is the same data as a **monotone map** between the underlying posets:

- For each `p ∈ C`, an object `F(p) ∈ D`.
- For each morphism `p ≤ q` in `C`, a morphism `F(p) ≤ F(q)` in `D` (i.e., monotonicity).
- Functoriality (preserving identities and composition) is automatic in thin categories.

So our maps `f`, `f_lo`, `f_hi` are functors between the thin categories `Λ` and `Y`.

### Galois connections as adjunctions

A general adjunction `L ⊣ R` between functors `L : C → D` and `R : D → C` is given by a **natural isomorphism of Hom-sets**:

```
Hom_D(L(c), d)  ≅  Hom_C(c, R(d))     natural in c, d.
```

In thin categories, each Hom-set is either empty or a singleton, so the bijection of Hom-sets degenerates to a **logical equivalence** of predicates:

```
"L(c) ≤_D d"  ⟺  "c ≤_C R(d)".
```

That is exactly the defining bi-implication of a Galois connection. Naturality is automatic (no nontrivial transformations to specify between thin functors). So:

> **A Galois connection is precisely an adjunction in the 2-category of thin categories.**

### Our adjoint triple, as functors

```
f_lo : Y → Λ    (functor, left adjoint to f)
f    : Λ → Y    (functor, right adjoint to f_lo, left adjoint to f_hi)
f_hi : Y → Λ    (functor, right adjoint to f)

Adjunction string:   f_lo ⊣ f ⊣ f_hi
```

The unit and counit are natural transformations between functors. In thin categories, each component is just an inequality, and naturality squares hold automatically:

For `f_lo ⊣ f`:

```
unit       η : id_Y ⇒ f ∘ f_lo            y ≤_Y f(f_lo(y))      for all y
counit     ε : f_lo ∘ f ⇒ id_Λ            f_lo(f(λ)) ≤_Λ λ      for all λ
```

For `f ⊣ f_hi`:

```
unit       η : id_Λ ⇒ f_hi ∘ f            λ ≤_Λ f_hi(f(λ))      for all λ
counit     ε : f ∘ f_hi ⇒ id_Y            f(f_hi(y)) ≤_Y y      for all y
```

These are the same round-trip inequalities derived earlier, now read as components of natural transformations.

### What the categorical view buys

For the algorithms in this framework: nothing operational. The one nugget worth keeping is that the round-trip `f ∘ f_lo : Y → Y` is the **closure operator** "round `y` up to the next value `f` attains" (and `f_lo ∘ f : Λ → Λ` the dual interior operator, "earliest `λ` with the same image"). The heavier machinery — adjoint functor theorems, monads/comonads in general, length-4 adjoint strings and geometric morphisms in topos theory — is real but decorative here; see Mac Lane, *Categories for the Working Mathematician*, ch. IV, if you want it.

## The base-change triple: what monotonicity actually buys

A *second* adjoint triple is in play — the **base-change triple**

```
Σ_g  ⊣  Δ_g  ⊣  Π_g
```

— and separating it from `f_lo ⊣ f ⊣ f_hi` says precisely what the monotonicity hypothesis is doing.

For **any** function `g : S → V` between **any** sets — no order, no monotonicity, no structure whatsoever — the substitution (base-change / reindexing) functor `Δ_g` pulls a family on `V` back to a family on `S`. On subsets it is the preimage:

```
Δ_g : P(V) → P(S),     Δ_g(T) = g⁻¹(T) = {s ∈ S : g(s) ∈ T}
```

and it has both a left and a right adjoint — dependent sum and dependent product along `g`. In the poset (truth-value) case these are the quantifiers, Lawvere's reading of `∃` and `∀` as adjoints to substitution:

```
Σ_g(A) = {v : ∃ s ∈ g⁻¹(v), s ∈ A}   =  g(A),  the direct image      ("∃")
Π_g(A) = {v : ∀ s ∈ g⁻¹(v), s ∈ A}   =  {v : g⁻¹(v) ⊆ A}             ("∀")
```

The triple exists unconditionally: `Δ_g` preserves arbitrary unions and intersections, and powersets are complete lattices, so both adjoints follow.

Note the **dual arrangement** relative to our triple. Base change puts the *backward* map `Δ_g` in the middle with *forward* adjoints; `f_lo ⊣ f ⊣ f_hi` puts the *forward* map `f` in the middle with *backward* adjoints. They are different objects living on different categories — families over `V` and `S`, versus the chains themselves.

### The bridge

When `Λ` and `Y` are chains and `f` is monotone, the fiber is order-convex, so

```
Δ_f({y})  =  f⁻¹(y)  =  [ f_lo(y), f_hi(y) ]
```

The Galois adjoints are the **endpoints of the base-change fiber**: `f_lo ⊣ f ⊣ f_hi` is base change *compressed to two numbers by the order*. The Fiber validity test `f_lo(y) > f_hi(y) ⟺ y ∉ image(f)` is exactly the statement that the compressed interval is empty.

That gives a one-line answer to what the monotonicity hypothesis of framework.md §I.1 buys:

> **Preimages always exist. Monotonicity is what makes them intervals** — hence representable by two endpoints, hence computable by two binary searches.

### Σ once you leave truth values: the tally and the Integral

`Σ_g` is a **fold over each fiber**, so it needs somewhere to land — and which monoid it lands in is exactly the enrichment. This framework uses three rungs of it, with `1` the constant family (so `Σ_g(1)(v)` folds over `g⁻¹(v)`):

| `Σ_g` valued in | `Σ_g(1)(v)` computes | appears here as |
|---|---|---|
| truth values `({⊥, ⊤}, ∨)` | is the fiber `g⁻¹(v)` non-empty? | `∃` — the image test `y ∈ image(f)` |
| counts `(ℕ, +)` | `#g⁻¹(v)`, the fiber cardinality | **the tally** — `RunningF.f`, read by `f_eval(v)` |
| a general monoid `(Y, ⊕, 0)` | `⊕` folded over the fiber | **the Integral** (framework.md §I.4) |

So `RunningF.f` is literally `Σ_g(1)` — the constant family pushed forward along the gap map, counted — and the framework's Integral is the same `Σ`, folded into an arbitrary monoid instead of into `ℕ`.

This also makes §I.4's structural requirement non-arbitrary. The Integral needs a monoid **because `Σ` is a fiberwise fold and a fold needs somewhere to land**; `Δ` needs nothing, which is exactly why Evaluation and base change are free (§I.1) while the Integral is the one operation carrying a precondition on `Y`.

### When monotonicity fails

For non-monotone `g`, the fiber `g⁻¹(v)` is an arbitrary subset with no endpoints to compress to. Base change survives untouched — it never needed order — but its *representation* cannot: the fibers must be stored. The computational realization is a hash keyed by value, holding `|g⁻¹(v)|` (a tally) or `g⁻¹(v)` itself (buckets).

| | fiber shape | representation | cost |
|---|---|---|---|
| `f` monotone | an interval | two endpoints | two binary searches, `O(log n)` |
| `g` arbitrary | an arbitrary subset | one bucket/count per value | hash, `O(1)` per lookup, `O(n)` space |

**Binary search is base change with order; a hash map is base change without it.** framework.md §VII.7 (LC 2025) is the worked non-monotone case: the gap map is non-monotone, so its fibers are tallied in a `RunningF` rather than located by adjoints.

### Ends and coends: where the `min` / `max` formulas come from

`Σ_g` and `Π_g` are the Kan extensions along `g` — the triple is `Lan_g ⊣ Δ_g ⊣ Ran_g` — and pointwise Kan extensions are *computed* by a coend and an end:

```
(Lan_g F)(v)  =  ∫^{s ∈ S}  V(g s, v) · F s          (coend;  ·  is the copower)
(Ran_g F)(v)  =  ∫_{s ∈ S}  F s ^ V(v, g s)          (end;    ^  is the power)
```

So (co)ends are not adjacent to this material — they are the formulas for the maps in the triple.

**The adjoints of `f` are an end and a coend.** For any adjunction `L ⊣ R`, co-Yoneda gives `R ≅ Lan_L(id)` and Yoneda gives `L ≅ Ran_R(id)`. Applied to `f_lo ⊣ f ⊣ f_hi`, both adjoints come out as Kan extensions of `id_Λ` **along the middle map `f`**; evaluating in a chain, where an end is an `inf` and a coend is a `sup`:

```
f_lo  =  Ran_f(id_Λ)  =  ∫_λ  λ ^ Y(y, f λ)   =  inf{λ : f(λ) ≥ y}     an END
f_hi  =  Lan_f(id_Λ)  =  ∫^λ  Y(f λ, y) · λ   =  sup{λ : f(λ) ≤ y}     a COEND
```

Those right-hand sides are verbatim the definitions in *Notation conventions* above and in framework.md §I.2. **The definitions are not stipulations — they are the pointwise Kan formulas**, which is where their shape comes from.

**A trap worth naming.** The pairing inverts relative to the obvious guess: the **lower** adjoint `f_lo` is the **end** (a limit, an `inf`), and the **upper** adjoint `f_hi` is the **coend** (a colimit, a `sup`). The canonical instance settles it — with `f` the inclusion `ℤ ↪ ℝ`:

```
ceiling  =  f_lo  =  END          floor  =  f_hi  =  COEND
```

This is the same lower/upper confusion the *Mnemonic* section warns about, one level up.

**The other two sightings.** The tally is a coend, `Σ_g(1)(v) = ∫^s [g s = v] · 1 = #g⁻¹(v)`. And the Integral `∫_{[a,b)} f = ⊕_{λ ∈ [a,b)} f(λ)` is a coend over the *discrete* category of indices — so the framework's `∫` notation is not merely a calculus analogy, it is literally correct. All four operations are therefore (co)ends: Evaluation trivially, Inversion and Fiber as Kan extensions of `id` along `f`, the Integral as a coend over a discrete index category.

**No machinery is doing any work.** Each of these degenerates:

| setting | the (co)end becomes | why |
|---|---|---|
| thin categories (chains) | `inf` / `sup` | hom-objects are truth values, so the wedge / dinaturality condition is vacuous |
| discrete categories (the tally, the Integral) | coproduct / fold over a fiber | no non-identity morphisms, so nothing to quotient by |

Coend machinery earns its keep only when hom-objects are non-trivial — sets with automorphisms, vector spaces, a groupoid whose cardinality is being taken. Nothing here has that. The identification is exact and computes nothing you would not write directly; it is recorded because it explains where the `min` / `max` formulas come from, not because any algorithm follows from it.

### Scope: how much of the triple is actually used

`Δ_g` and `Σ_g` do the work: `Δ_g` is the fiber, `Σ_g` folded into `(ℕ, +)` is the tally, and `Σ_g(S)` appears incidentally as the tally's keyset — the image of `g` — so "key absent from the tally" is the non-monotone analogue of the emptiness test above. **`Π_g` is unused**: nothing in these problems asks whether an entire fiber satisfies a condition. The triple is named here because it explains the monotone / non-monotone boundary, grounds §I.4's monoid requirement, and identifies the `min` / `max` definitions as Kan formulas — not because all three maps are exercised, and not because the (co)end presentation computes anything new. No algorithm in this framework follows from any of it.

## Why this proof matters: it identifies the search's target

The Galois connection identifies the value binary search returns — `f_lo(y)`. The argument that the halving finds it:

1. Binary search relies on a **monotone Boolean predicate** on the chain `Λ`. The predicate `P(λ) := [f(λ) ≥ y]` is monotone non-decreasing in `λ` because `f` is monotone non-decreasing — if `f(λ) ≥ y` and `λ' ≥ λ`, then `f(λ') ≥ f(λ) ≥ y`, so `P(λ')` holds.

2. A monotone Boolean predicate on a chain has a unique transition point `λ*` such that `P(λ) = false` for `λ < λ*` and `P(λ) = true` for `λ ≥ λ*`.

3. By the Galois connection, that transition point is exactly `λ* = f_lo(y)`. Both directions of the equivalence are needed: (⇒) ensures that any `λ` with `P(λ)` is at least `f_lo(y)`; (⇐) ensures that `f_lo(y)` itself satisfies `P`.

4. Binary search converges to `λ*` in O(log |Λ|) by halving the search range, using the monotone predicate as the decision oracle at each midpoint. The result is `f_lo(y)`.

Without the Galois connection, "find the smallest `λ` with `f(λ) ≥ y`" wouldn't be well-defined as a binary-searchable problem. So the Galois connection is the order-theoretic fact that identifies the search's target as `f_lo(y)` — a unique, well-defined value. Steps 1, 2, and 4 are what make the halving converge to it.

## Why this is exhaustive

The four cells combine two structural choices:

- **Granularity**: is the query at a point or over an interval? This is forced — the order-convex subsets of a chain are exactly points and intervals, so there is no third granularity.
- **Direction**: are we querying `f` (Λ → Y) or its adjoints (Y → Λ)? This is a convenient arrangement rather than a forced dichotomy: there is one forward map `f` but *two* adjoints (`f_lo`, `f_hi`), so "preimage" is really two operations (see framework.md §I.2).

So the **four cells** are the working picture for a monotone parametric family. Higher-level patterns (segment trees, BITs, persistent structures, parametric search proper) are *implementations* of these primitives, often optimized for batches or dynamic updates.

## Where common algorithmic moves fit

| Move | Cell | Notes |
|---|---|---|
| Array index / hash keyed by **input** | (Image, point) | Evaluates `f` at a point. Trivial, O(1). |
| Hash keyed by **value** (tally / buckets) | (Preimage, point) | Stores the fibers `g⁻¹(v)` outright — `Σ_g(1)` in `(ℕ, +)`. The non-monotone substitute for binary search: O(1) per lookup, O(n) space. |
| Direct function call | (Image, point) | Cost = `eval(f)`. |
| Prefix sum / cumulative table | (Image, range) | Aggregator `A` = sum; precompute once for O(1) per range query. |
| Sliding window / two pointers | (Image, range) | Aggregator `A` is incrementally updatable. |
| Inclusion-exclusion (`F(b+1) − F(a)`) | (Image, range) | Aggregator `A` = count or sum, with `F` the strictly-below cumulative form. |
| Segment tree / Fenwick tree | (Image, range) | When `f` is dynamic; O(log n) per range query. |
| Binary search | (Preimage, point) | The canonical primitive of this cell. |
| Parametric search (Megiddo) | (Preimage, point) | Generalization with a parallel-decision speedup. |
| Range count / quantile range | (Preimage, range) | Two binary searches. |
| Order-statistics tree query | (Preimage, range) | Same primitive, different data structure. |

Each row is one of the four primitives applied with a specific implementation. The four-cell table is the *taxonomy*; the rows are the *zoology*.

## The Galois-connection backbone

The whole table sits inside one order-theoretic fact: a monotone `f` between totally ordered sets has a **Galois adjoint** `f_lo` (and dually `f_hi`), satisfying `f(λ) ≥ y ⟺ λ ≥ f_lo(y)` (proved above). Once you have this:

- (Image, point) computes `f` directly.
- (Preimage, point) computes `f_lo` directly — that's binary search.
- (Image, range) is `f` applied to an interval, summarized.
- (Preimage, range) is `f_lo` and `f_hi` applied at endpoints — `[f_lo(y₁), f_hi(y₂)]`.

So the four cells are: forward at a point, forward at two-or-more points, adjoint at a point, adjoint at two points. The Galois connection between `f` and `f_lo` / `f_hi` is the structural fact that makes "preimage-via-binary-search" work, and the table is just the four ways of asking questions of the (`f`, `f_lo`, `f_hi`) triple.

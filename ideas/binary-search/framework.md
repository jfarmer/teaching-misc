# Binary Search Framework: A Categorical Scaffold

A self-contained writeup of a framework for solving problems in the "binary search / cumulative sum / monotone function" family. Includes the categorical structure, a three-phase pedagogy, templates, worked examples, and notes on the framework's limits.

## What this framework is (and isn't)

**It is** three things:

1. A **diagnostic tool** — when stuck, the Phase 1 / 2 / 3 structure tells you *where* you're stuck. "Which phase are you in?" narrows a bug to a third of the surface area.
2. A **classifier** — once you've solved or read a problem, the framework names what kind of operation it was (Evaluation, Inversion, Fiber, Integral), which side (`f` or `F`), and which optimization moves applied. This makes families of problems visible.
3. A **library of templates** — once you've identified the parameters (Phase 1), the code (Phase 2) is mechanical; the optimizations (Phase 3) are licensed by specific structural properties.

**It is not** a derivation system. The hardest step — identifying `f`, the side, and the operation — is creative work the framework helps you *recognize* but doesn't *derive*. Once the parameters are settled, the templates and optimization signals are mechanical. Before then, the framework provides cues but not answers.

This document is intended to be given to reviewers (human or LLM) for feedback. Sections with specific questions for reviewers are marked **[FEEDBACK]**.

## Provenance: none of the mathematics is new

Every mathematical claim here is standard; the contribution is the synthesis and the pedagogy, not the theorems. The pieces come from three literatures that rarely cite one another.

- **Order theory / program calculation** (the adjoint triple, §I.2). "Binary search *computes* a Galois adjoint of a monotone function" is exact-standard order theory. The canonical baby case is the floor/ceiling adjunction `⌈−⌉ ⊣ (ℤ ↪ ℝ) ⊣ ⌊−⌋` (nLab, *floor*); our `f_lo` / `f_hi` generalize ceiling / floor to an arbitrary monotone `f`, and are literally `bisect_left` / `bisect_right − 1`. See Backhouse, *An analysis of the calculational content of Galois connections* (LNCS 2297, 2002); Mu & Oliveira, *Programming from Galois Connections* (JLAP 81(6), 2012) — the closest published match to "binary search on the answer," where a superlative spec is solved by computing an adjoint; Erné, *A Primer on Galois Connections* (1993); Ore, *Galois Connexions* (1944). What is **not** in this literature is the application to `bisect` — that packaging is the contribution, not a theorem.
- **Finite / discrete calculus** (§I.5, §VI.2). `Δ`, `Σ`, the discrete FTC, and the antidifferentiation rules are textbook finite calculus: Boole (1860), Jordan (1939), Graham–Knuth–Patashnik, *Concrete Mathematics* §2.6. The prefix-sum-as-discrete-integral framing is *already* explicit in competitive-programming pedagogy (PEGWiki, *Prefix sum array and difference array*), so we cite it rather than claim it.
- **Range-query complexity** (§I.4, Part V). The "which algebraic structure → which data structure" mapping has a genuine complexity backbone, not just folklore: the group-vs-semigroup gap is a theorem (Yao, STOC 1982; Alon–Schieber, 1987).

One result we lean on but don't prove: the two-pointer / sliding-window monotonicity rule (Part V) is the 1-D shadow of the monotone-optimum property that the total-monotonicity / Monge–SMAWK theory of DP speedups exploits in 2-D (Aggarwal–Klawe–Moran–Shor–Wilber 1987; Yao 1980). We use the special case and point to the general one.

---

## Contents

- [Part I — The Framework](#part-i--the-framework)
- [Part II — The Pedagogy: Three Phases](#part-ii--the-pedagogy-three-phases)
- [Part III — Phase 1: Parameterize](#part-iii--phase-1-parameterize)
- [Part IV — Phase 2: Templates](#part-iv--phase-2-templates)
- [Part V — Phase 3: Optimize](#part-v--phase-3-optimize)
- [Part VI — The FTC Route for Integral Problems](#part-vi--the-ftc-route-for-integral-problems)
- [Part VII — Worked Examples](#part-vii--worked-examples)
- [Part VIII — When the Framework Applies](#part-viii--when-the-framework-applies)
- [Part IX — Diagnosing Failure](#part-ix--diagnosing-failure)
- [Appendix — Open Questions for Feedback](#appendix--open-questions-for-feedback)

---

## Part I — The Framework

### I.1 The setup

Let `Λ` and `Y` be **chains** (totally ordered sets). Let `f : Λ → Y` be a function. **Monotonicity is not a global assumption** — it's a per-operation requirement, attached only where needed:

| Operation | Required structure |
|-----------|-------------------|
| **Evaluation** | None beyond the function itself. |
| **Inversion / Fiber on `f`** | `f` must be monotone (or a monotone predicate constructed from `f`). The adjoint triple `(f_lo, f, f_hi)` requires this. |
| **Integral** | `Y` must be a monoid `(Y, ⊕, 0)`. A **group** (monoid with inverses) for the prefix-difference shortcut. No monotonicity needed on `f`. |
| **Inversion / Fiber on `F`** | `F` (the antidifference of `f`) must be monotone. This is a *derived* property — typically holds when `f ≥ 0` in an ordered monoid. |

In code: `Λ` is the input space (array indices, candidate answers, value bounds), `Y` is the output space (values, counts, booleans). Where monotonicity is required, it means "as input grows, output grows or stays the same" (or the dual: non-increasing).

The Integral / FTC route (Part VI) runs on `f` that need not be monotone — `f(B) = #{S : P(S) = B}` bounces around with `B`; there it is the antidifference `F` that is monotone, from `f ≥ 0`.

### I.2 The adjoint triple

For a monotone `f` on a **finite** chain — any array, any bounded candidate range — two **Galois adjoints** exist:

```
f_lo(y)  =  min { λ ∈ Λ  :  f(λ) ≥ y }
f_hi(y)  =  max { λ ∈ Λ  :  f(λ) ≤ y }
```

On a finite chain the `min` and `max` are always attained, so both adjoints are defined; the `bisect` boundary returns (`n` from `bisect_left`, `−1` from `bisect_right − 1`) are the `±∞` sentinels for a value no `λ` reaches. (For infinite chains the condition is well-foundedness — `f_lo` needs every nonempty subset bounded below to have a minimum, `f_hi` the dual — equivalently that `f` has no jumps; see `image-preimage-table.md`.)

By the **Galois biconditional**:

```
f(λ) ≥ y    ⟺    λ ≥ f_lo(y)
f(λ) ≤ y    ⟺    λ ≤ f_hi(y)
```

Together, `(f_lo, f, f_hi)` form an **adjoint triple**, written `f_lo ⊣ f ⊣ f_hi`: `f_lo` is the lower (left) adjoint of `f`, and `f_hi` is the upper (right) adjoint. The canonical instance is floor and ceiling: with `f` the inclusion `ℤ ↪ ℝ` the triple is `⌈−⌉ ⊣ (ℤ ↪ ℝ) ⊣ ⌊−⌋` (nLab, *floor*), so `f_lo` / `f_hi` are ceiling / floor taken against an arbitrary monotone `f`. Concretely `f_lo = bisect_left` and `f_hi = bisect_right − 1` — equalities, not analogies.

The biconditional fixes the *specification* of `f_lo` / `f_hi` — which value the search returns. The adjoint triple gives the vocabulary; the algorithm underneath is ordinary binary search.

**What the monotonicity hypothesis buys.** Preimages exist for *any* function whatsoever — that is the base-change triple `Σ ⊣ Δ ⊣ Π`, which needs no structure. Monotonicity is what makes a fiber an *interval*, so that `f⁻¹(y) = [f_lo(y), f_hi(y)]` is representable by two endpoints and computable by two binary searches. When it fails, the fibers must be stored instead of located — a tally rather than an adjoint (§VII.7). See `image-preimage-table.md`, *The base-change triple*.

This is the *only* categorical content needed for most of the framework. The triple has a built-in **asymmetry**: two adjoints go `Y → Λ` (the preimage direction) and one map goes `Λ → Y` (the image direction). That asymmetry is structural, and it is why the operation table is not a clean 2×2 (see §I.3).

### I.3 Layer 0: the three core operations

Two primitives are available using only the order on `Λ` and `Y`:

1. **Evaluation** — apply `f`: given `λ`, compute `f(λ)`.
2. **Inversion** — apply an adjoint: given `y`, compute `f_lo(y)` or `f_hi(y)`. Threshold queries. Two variants (low / high) corresponding to the two adjoints.

Plus one **named pattern** built from paired Inversion:

3. **Fiber** — apply both adjoints together: given `y` (or interval `[y₁, y₂]`), compute the preimage interval `[f_lo(y), f_hi(y)]` (or `[f_lo(y₁), f_hi(y₂)]`).

**Note on counting.** Structurally, Fiber is not a fresh primitive — it's the paired application of the two Inversion variants. We name it as a pattern because LC 34–style problems use exactly this paired form, and the validity test `left > right ⇔ y ∉ image(f)` is a fact about the *pair*, not about either adjoint individually. So "Fiber" is teachable as a named unit while remaining derived. The structurally honest count of Layer-0 primitives is **two** (Evaluation, Inversion); the practical operation list is **three** (Evaluation, Inversion, Fiber).

### I.4 Layer 1: the Integral bridge

A fourth operation, **Integral**, exists only when `Y` has additional structure:

```
∫_{[a, b)}  f  =  ⊕_{λ ∈ [a, b)}  f(λ)
```

Requires `Y` to be a monoid `(Y, ⊕, 0_Y)`. The Integral aggregates `f` over a contiguous interval of inputs using the monoid operation `⊕` (sum, max, gcd, set-union, etc.). It's a finite monoid-fold over an interval — nothing more exotic.

The Integral is *not* a Layer-0 op because it requires structure (`Y` as a monoid) beyond the order. It's the **bridge** between the f-side and the F-side (see I.5 below).

When `Y` is a **group** (monoid with inverses), the Integral admits the prefix-difference shortcut:

```
∫_{[a, b)}  f  =  F(b)  ⊖  F(a)
```

where `F` is the antidifference of `f` (the cumulative function). This is the **discrete fundamental theorem of calculus**.

Group structure is what makes the shortcut possible. With inverses, range aggregates are `O(1)` after an `O(n)` prefix pass; for a general semigroup (no inverses) online range products *cannot* be made `O(1)` in linear space — the per-query cost grows like the inverse-Ackermann `α(n)` (Yao, STOC 1982; Alon–Schieber 1987) — and idempotent semigroups recover `O(1)` only by tolerating overlap (sparse tables). Which structure `Y` carries has a genuine complexity answer, and Part V's licensing table is that answer in miniature.

**Scope of the unification.** The Integral op categorically unifies all monoid-folds over intervals — sums, products, max/min/gcd, range XOR, range matrix-products, range set-unions, etc. That's the unification at the level of *what the operation is*. The framework's *algorithmic* unification is narrower: the FTC route (Part VI) and the optimization table (Part V) cover speedups licensed by structural properties of `Y` (group for prefix-difference, idempotence for sparse tables) or of the parameter map in Layer 2 (monotonicity for sliding windows). Techniques like **constant-sequence binary lifting (matrix exponentiation)** formally compute an Integral but use a speedup licensed by structure on `f` (constancy), not on `Y`. They're adjacent to the framework — instances of the Integral op formally — but not unified with FTC by any deeper categorical mechanism. The categorical unification stops at "monoid-fold over interval"; past that, the techniques diverge.

### I.5 Sides: `f` and `F`

For any `f : Λ → Y` with `Y` a monoid, define the **antidifference**:

```
F : Λ → Y
F(B)  =  Σ_{B' < B}  f(B')         with  F(min Λ) = 0_Y
```

(Using half-open convention — see I.7.)

**The recognition moment.** `F` is literally an antiderivative of `f`. The relation

```
F(b)  −  F(a)  =  Σ_{a ≤ x < b}  f(x)
```

is the **discrete fundamental theorem of calculus** — the same algebraic form as the continuous version, sums for integrals and the forward difference `Δ` for the derivative `d/dx`. The discrete version is in fact easier: it is one line of telescoping, `Σ_{a ≤ x < b} (F(x+1) − F(x)) = F(b) − F(a)`, with none of the limiting argument the continuous FTC needs. Where prefix sums have felt calculus-flavored, that feeling is right — it is the same toolkit, in a setting where the hard analytic step is absent.

`f` and `F` are related by the mutually inverse operations `Δ` (forward difference) and `Σ` (antidifference):

```
F  =  Σ f          (antidifference)
f  =  Δ F          (forward difference, requires group structure on Y)
```

`Σ` is a right inverse of `Δ`: `ΔΣ = id` exactly, while `ΣΔ` recovers `f` only up to its basepoint value — `ΣΔf = f − f(min Λ)`. So `Δ` and `Σ` are inverse **up to an additive constant**, exactly as `d/dx` and `∫` are; our convention `F(min Λ) = 0` (§I.7) pins that constant, so `F` is a single well-defined function. `F` is the same type as `f` (`Λ → Y`) — two faces of the same data, a function and its antiderivative.

The three Layer-0 operations apply on **either side**, conditional on the relevant monotonicity:
- f-side: `f(λ)` always; `f_lo(y)`, `f_hi(y)`, Fiber when `f` is monotone.
- F-side: `F(λ)` always; `F_lo(y)`, `F_hi(y)`, Fiber when `F` is monotone (derived from `f ≥ 0` in an ordered monoid).

So the count "three operations × two sides = six" is conceptual, not unconditional — F-side Inversion / Fiber depend on the derived monotonicity of `F`, which is a substantive condition on `f`. The **Integral is the bridge** that crosses between the sides: an f-side question (aggregate `f` over an interval) is answered by F-side evaluations (`F(b) ⊖ F(a)`).

Many problems require recognizing which side to work on. The **F-side trigger**: when the question involves a sum, count, or aggregate over a window or prefix, work on `F`.

### I.6 Layer 2: parametrized families

When a problem asks the same Layer-0 query for many values of a parameter `j ∈ J`, define

```
answer(j)  =  some Layer-0 op with parameter j
```

If `answer(j)` is **monotone** in `j` (which happens when the composition of monotone maps gives it), the family of answers can be computed by a **single sweep** — the *scan upgrade*. In code: sliding window, two pointers, monotonic deque (when `F` is non-monotone but answer-parameter changes are bounded), BIT or merge sort (when `F` is non-monotone and queries are random-access).

This is **`scan` at the parameter level** — the same primitive that builds `F` from `f` at Layer 1.

### I.7 Conventions

Half-open intervals `[a, b)` everywhere:

- `F(B) = Σ_{B' < B} f(B')` — cumulative strictly below `B`.
- Discrete FTC: `Σ_{B ∈ [a, b)} f(B) = F(b) − F(a)`. No off-by-one on the lower bound.
- Closed-interval question `[a, b]` rewrites as `[a, b + 1)`.

Off-by-one lives on the upper bound (`+1`), matching Python's `range(a, b)` and slicing.

---

## Part II — The Pedagogy: Three Phases

Every problem in the framework is solved in three phases:

1. **Phase 1 — Parameterize.** Identify the framework parameters that select a template. No code. **This is the creative work** — the framework provides cues (cheat sheets in Part III) but does not derive the choice of `f`. Most stuckness lives here.
2. **Phase 2 — Translate.** Fill the template. Write conceptually transparent code. **Mechanical once Phase 1 is settled.** No optimizations.
3. **Phase 3 — Optimize.** For each optimization, name the structural property that licenses it, then apply. **Mechanical given the licensing-signal table.**

The pedagogy borrows from `recursion/README.md` (fill-in-the-blank templates) and `backtracking/README.md` ("find a tree, translate it literally, then optimize"). The framework's value is making Phase 2 and Phase 3 mechanical so wheel-spinning concentrates in Phase 1 where the actual modeling work lives.

**Students should not attempt Phase 3 until they can produce Phase 2 without thinking.** Writing slow but correct code at Phase 2 is permitted and expected.

Used as a **diagnostic**, the phases give crisp triage when something fails: see Part IX.

---

## Part III — Phase 1: Parameterize

### III.1 The parameter table

From the problem statement, name:

| Parameter | What it is | Possible values |
|-----------|------------|-----------------|
| `f` | The function chosen for the problem (Tier-1 insight) | (problem-specific) |
| **side** | Work with `f` or `F`? | `f` / `F` |
| **operation** | Which Layer-0 op? | Evaluation / Inversion / Fiber / Integral |
| **adjoint** (if Inversion) | Low or high? | `f_lo` / `f_hi` |
| **monoid** (if Integral) | Aggregator on `Y` | `+`, `max`, `min`, `xor`, ... |

Monotonicity is a per-operation condition (see §I.1), not a parameter fixed up front. If the chosen operation is Inversion or Fiber on `f`, then `f` (or the predicate constructed from `f`) must be monotone; if it is Inversion or Fiber on `F`, then `F` must be monotone (typically from `f ≥ 0`).

### III.2 Cheat sheets

**Picking the operation from question wording:**

- "compute" / "evaluate" / "find the value at" → **Evaluation**
- "smallest/largest input with property" / "minimum/maximum threshold" → **Inversion**
- "first and last position" / "range of inputs matching" → **Fiber**
- "sum / aggregate / total over a range" → **Integral**

**Picking the side:**

- Question asks about pointwise values of a function → `f`-side.
- Question involves a **sum/aggregate over a window or prefix** → `F`-side.
- Question involves a **running count above/below a threshold** → `F`-side (over the count distribution).

### III.3 When the Integral is dispensable

The Integral is needed exactly when the problem **aggregates values over a range of inputs**. No aggregation → no Integral.

Two large families where Integral is *never* needed:

**Family A — Sorted-array search.** `f(i) = nums[i]` for sorted `nums`. Pure Inversion or Fiber on `f`. Examples: LC 704, 35, 34. (Rotated-array, peak, parity, and median problems — 33, 81, 153, 154, 162, 540, 1095, 4 — are *not* plain `f(i) = nums[i]`; they run Inversion on a constructed monotone predicate. See §VIII.2 and Family B.)

**Family B — Binary search on the answer.** `f(λ) = feasibility(λ)` or `monotone_quantity(λ)`. Inner Evaluation may sum over fixed data, but doesn't need FTC machinery. Examples: LC 875, 1011, 1482, 1283, 410, 668, 719, 2071.

**Family B′ — kth-smallest via a count oracle.** A special case of Family B worth naming: Inversion on the *value* axis with predicate `count(≤ v) ≥ k`, monotone because `c(v) = #{items ≤ v}` is a non-decreasing CDF; the answer is `f_lo(k)`. The inner count oracle is itself a Layer-0 op — plain Evaluation, an Integral, or a two-pointer count — so these problems *compose* an Inversion over a nested operation. Examples: LC 378, 668, 719, 4 (median as the `k`th order statistic). (Roster representative, not exhaustive.)

For these families, the student needs only Inversion / Fiber and never engages with `F` or monoids. A minimal course can cover them without introducing the Integral.

The Integral becomes mandatory for:

- **Range sum / aggregate queries.** LC 303, 304, 307, 1310.
- **Counting subarrays/subsequences with a property** (which always reduces to aggregating an indicator over a range or value bound). LC 209, 560, 974, 1248, 525, 1838, 795, 327, 862.
- **Running count / CDF queries over evolving data.** LC 315, 493, 1395, 2179.

---

## Part IV — Phase 2: Templates

The conceptually transparent translation of each operation. Templates are correct first; optimization is Phase 3.

**Note on monotonicity in `f_lo` / `f_hi`.** The Inversion templates take a monotone predicate, so binary search is the body — evaluate the predicate at each midpoint and halve. Inversion needs monotonicity; the other operations do not (see §I.1).

```python
# --- EVALUATION ---
# Just apply f at a point. Whatever computing f means, do that.
def evaluate(f, x):
    return f(x)


# --- INVERSION (f_lo) ---
# Smallest x in [lo, hi) with predicate(x) True.
# Predicate must be monotone False -> True.
# Returns hi if no x in [lo, hi) satisfies the predicate.
def f_lo(predicate, lo, hi):
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo                              # == hi if predicate never True


# --- INVERSION (f_hi) ---
# Largest x in [lo, hi) with predicate(x) True.
# Predicate must be monotone True -> False (the dual case).
# Returns lo - 1 if no x in [lo, hi) satisfies the predicate.
def f_hi(predicate, lo, hi):
    res = lo - 1                           # explicit "no answer" sentinel
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            res = mid                      # update on success
            lo = mid + 1
        else:
            hi = mid
    return res


# --- FIBER ---
# Preimage interval of y under f. Two adjoint calls.
def fiber(f, y, lo, hi):
    left  = f_lo(lambda x: f(x) >= y, lo, hi)
    right = f_hi(lambda x: f(x) <= y, lo, hi)
    if left > right:
        return None                        # y is not in image(f)
    return (left, right)


# --- INTEGRAL ---
# Aggregate f over [a, b) using monoid (Y, combine, identity).
# Slow on purpose; optimization (prefix-difference) is in Phase 3.
def integral(f, a, b, combine, identity):
    acc = identity
    for x in range(a, b):
        acc = combine(acc, f(x))
    return acc


# --- RUNNING-F (when f mutates between queries) ---
class RunningF:
    def __init__(self):
        self.f = {}                            # value -> count (or other monoid element)

    def update(self, v, delta=1):              # point update on f
        self.f[v] = self.f.get(v, 0) + delta

    def f_eval(self, v):
        return self.f.get(v, 0)

    def F_eval(self, threshold):               # F(threshold) = sum f(v) for v < threshold
        return sum(c for v, c in self.f.items() if v < threshold)

    def F_range(self, lo, hi):                 # sum f(v) for v in [lo, hi)
        return sum(c for v, c in self.f.items() if lo <= v < hi)
```

---

## Part V — Phase 3: Optimize

Each optimization is licensed by a *specific* structural property. The student should be able to *point to the property* before applying the optimization.

| Optimization | Licensing signal | Replaces |
|--------------|------------------|----------|
| **Prefix sum + difference** | `(Y, ⊕)` has inverses (is a group) | Iterated `combine` in `integral` |
| **BIT (Fenwick)** | `f` mutates between queries on `F`; `(Y, ⊕)` is a group; queries are prefix sums or point updates | `O(|f|)` per query in `RunningF` |
| **Segment tree** | `f` mutates and aggregate isn't a group (range-max, range-min), OR range updates needed | Recomputing or BIT when BIT can't | 
| **SortedList / sorted multiset** | `f` mutates and queries are order-statistic / rank-based on values | `O(|f|)` per query in `RunningF` |
| **Sliding window / two pointers** | Two conditions together: the answer-parameter is monotone in the sweep parameter, *and* the window statistic can be retracted at the trailing edge (invertible/subtractable, or otherwise `O(1)`-removable) | Per-step search inside a scan |
| **Monotonic deque** | The window statistic is a selection under a **total order on values** — sliding-window max / min — so a dominated element can be dropped | Per-step search / running aggregate inside a scan |
| **Sparse table** | Static data with an **idempotent** aggregate (max, min, gcd, bitwise-or): overlapping halves make an `O(1)`, overlap-tolerant range query correct | `O(log n)` segment-tree query on static idempotent data |
| **Difference array** | Range-add / point-read; `(Y, ⊕)` is a group (the closing `⊖δ` needs an inverse) — the transpose of prefix-sum | Per-update `O(range)` application |
| **Two-stack window (SWAG)** | Moving window whose aggregate is associative but **not invertible** (gcd, or, and) — the trailing edge can't be subtracted, so amortized `O(1)` via two stacks | Recompute per window |
| **Merge sort with counting** | Batched Fiber-counting on non-monotone `F` | Streaming queries on a multiset |

The deque and the sparse table are not interchangeable. The deque tracks sliding-window **max / min** — it drops any element dominated under the value order, so it needs that total order, not idempotence. An idempotent aggregate with no dominance order (`gcd`, bitwise-`or`) instead uses a **sparse table** (static) or a two-stack window (dynamic). And the sliding-window row needs *both* of its conditions: a monotone frontier is not enough without a statistic you can retract at the trailing edge — the `sum` and `or` cases in `range-count-exercises.py` each fail exactly one condition.

**Binary search is not in this table** — it's already in the `f_lo` / `f_hi` templates, because the Inversion templates presuppose monotonicity of their predicate (see §I.1).

**None of these optimizations is automatic.** Each is a separate decision triggered by a structural property the student must notice. The framework gives the baseline; the student adds optimizations one at a time with stated reasons.

**Scope of this table.** Every entry above is licensed by a property of `Y` (group, idempotent, etc.) or of the parameter map in a Layer-2 family (monotone, bounded changes). Optimizations licensed by properties of `f` itself — most notably **constant-sequence binary lifting (matrix exponentiation)**, which exploits `f` being constant on the range to compute `⊕_{x ∈ [0, n)} f = c^n` in `O(log n)` — aren't included. Such techniques formally compute an Integral but use a speedup mechanism the framework's optimization signals don't predict; the categorical unification stops at "this is a monoid-fold." Treat them as adjacent techniques, not framework-derived ones.

### Concrete substitutions

```python
# --- Prefix-sum Integral (group case) ---
class PrefixIntegral:
    def __init__(self, values, combine, inverse, identity):
        self.F = [identity]
        for v in values:
            self.F.append(combine(self.F[-1], v))
        self.combine = combine
        self.inverse = inverse

    def query(self, a, b):                     # aggregate over [a, b)
        return self.combine(self.F[b], self.inverse(self.F[a]))


# --- BIT-based RunningF ---
# Standard Fenwick tree, O(log V) update + prefix query.
# (Omitted for brevity; see exercises.py.)


# --- Two-pointer sliding window ---
# For parametrized family with monotone answer(j).
def slide(check, n):
    i = 0
    for j in range(n):
        while not check(i, j):
            i += 1
        yield (i, j)
```

---

## Part VI — The FTC Route for Integral Problems

**This is the situation where the calculus instinct is the right instinct.** Find an antiderivative, evaluate at the endpoints, subtract. The only new content beyond what you already know from calculus is what "antiderivative" means when the domain is integers — which §VI.2 covers as a small set of discrete-calculus rules, structurally analogous to the integration rules you've already seen.

The FTC route fires whenever the question has the shape "count / aggregate over a value range." The Integral becomes the protagonist, and the discrete FTC turns the problem into "find `F`, evaluate `F(right + 1) − F(left)`."

**Monotonicity is not required for the FTC route.** The route operates on `f : Λ → Y` and constructs `F` such that `ΔF = f`. The only structural requirements are:

- `Y` is a monoid `(Y, ⊕, 0)` for `F = Σf` to be well-defined.
- `Y` is a group for the prefix-difference form `F(b) ⊖ F(a)`.

`f` itself can be any function on a chain valued in `Y`. In typical counting problems, `f(B) = #{S : P(S) = B}` is *not* monotone — counts vary up and down with `B`. The antidifference `F(B) = #{S : P(S) < B}` happens to be monotone (from `f ≥ 0`), which a later Inversion on `F` could use; FTC itself does not need it.

The FTC walk constructs `F` from `f` as "integration-style reasoning" — the discrete analog of finding an antiderivative in continuous calculus. The student is doing genuine derivation work: applying rules (symbolic, constraint relaxation, or bijective) to produce `F` from `f`.

### VI.1 The FTC walk

**Step 1** — write the answer as a literal sum of indicators:

```
answer  =  Σ_S  [P(S) ∈ [a, b]]
```

**Step 2** — swap the order of summation; let `f(B)` appear:

```
answer  =  Σ_{B ∈ [a, b + 1)}  f(B)        where  f(B) = #{S : P(S) = B}
```

**Step 3** — recognize as a discrete integral:

```
answer  =  ∫_{[a, b + 1)}  f(B)  dB
```

**Step 4** — apply discrete FTC with some antidifference `F`:

```
answer  =  F(b + 1)  −  F(a)
```

**Step 5** — find `F` (see VI.2).

**Step 6** — verify `F` is easier to compute than `f` directly, and write the algorithm.

### VI.2 Computing the antiderivative

Three routes, in order of frequency for this problem family:

**Route 1 — Symbolic rules** (for closed-form `f`):

| `f(B)` | `F(B)` | Name |
|--------|--------|------|
| `1` | `B` | Constant rule |
| `B^(n) = B(B−1)…(B−n+1)` | `B^(n+1) / (n + 1)` | Power rule (falling factorial basis) |
| `c^B` (`c ≠ 1`) | `c^B / (c − 1)` | Exponential rule |
| Linear combinations | Same | Linearity |

For products / discrete integration by parts (Abel summation), see Graham–Knuth–Patashnik, *Concrete Mathematics*, ch. 2 — the identity has indexing subtleties (a shift to `g(k+1)` on the right) that don't compress to a single table row.

**Route 2 — Constraint relaxation** (the LC workhorse, for counting `f`):

If `f(B) = Σ_S [P(S) = B]`, then

```
F(B) = Σ_S [P(S) < B]                      (half-open: F is "strictly below B")
```

**Antidifference relaxes the predicate from `= B` to `< B`.**

Why: `[P(S) = B] = [P(S) < B + 1] − [P(S) < B]`, so summing over `S` gives `f = ΔG` for `G(B) = Σ_S [P(S) < B]`. This is the finite difference of an indicator — the `f = ΔF` relation of §I.5 for a counting `f`. In half-open form, with `F(B) = #{S : P(S) < B}`: `count(P = B) = F(B + 1) − F(B)` and `count(P ∈ [a, b]) = F(b + 1) − F(a)`. (Competitive-programming folklore calls this the **"atMost" trick**, where `atMost(B) = F(B + 1)`.)

Pedagogically useful when the relaxed predicate is *easier* than the original. For `P = max`: "max < B" reduces to "all elements < B," which has run-length structure. For `P = |S|` or `P = sum(S)`, similar simplifications often exist.

The rule always yields a valid antidifference; the useful question is whether the relaxed `< B` predicate is cheaper to evaluate than `= B`:

| Original `f(B)` predicate | Relaxed `F(B)` predicate | Easier? |
|---|---|---|
| `max(S) = B` | `max(S) < B` | yes — "all elements < B," run-length scan |
| `min(S) = B` | `min(S) < B` | yes — "some element < B" (via complement) |
| `|S| = B` | `|S| < B` | often yes |
| `sum(S) = B` | `sum(S) < B` | sometimes — depends on `S` |
| `S contains v` | (predicate doesn't shift on a value bound) | no |

**Route 3 — Combinatorial bijection** (last resort): find a direct interpretation of `F(B)`. Real cleverness; problem-specific.

---

## Part VII — Worked Examples

Seven examples spanning the framework: Inversion (Koko), Integral-via-FTC (LC 795), F-side Inversion (LC 209), Running F (LC 315), F-side Fiber (LC 327), a non-group Integral (LC 2447), and a swept Running F (LC 2025).

### VII.1 LC 875 Koko Eating Bananas (Inversion)

**Problem.** Given `piles` (positive ints) and `h`, find the minimum `k` such that `Σᵢ ⌈piles[i] / k⌉ ≤ h`.

**Phase 1:**

| Parameter | Value |
|-----------|-------|
| `f` | `f(k) = total_hours(k) = Σᵢ ⌈piles[i] / k⌉` |
| side | `f` |
| operation | Inversion |
| adjoint | `f_lo` on the feasibility predicate |

**Phase 2:**

```python
from math import ceil

def f_lo(predicate, lo, hi):
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

def min_eating_speed(piles, h):
    def f(k):
        return sum(ceil(p / k) for p in piles)
    def feasible(k):
        return f(k) <= h
    return f_lo(feasible, 1, max(piles) + 1)
```

**Phase 3:** No optimizations license. Binary search is already in the template (the Inversion template's premise, per §I.1). Inner sum has constant weight, so prefix-difference doesn't help. Single query, no scan. Phase 2 is final.

### VII.2 LC 795 Number of Subarrays with Bounded Maximum (Integral via FTC)

**Problem.** Count subarrays whose max is in `[left, right]`.

**Phase 1 (FTC walk):**

```
answer  =  Σ_S  [max(S) ∈ [left, right]]
        =  Σ_{B ∈ [left, right + 1)}  f(B)         where  f(B) = #{S : max(S) = B}
        =  ∫_{[left, right + 1)}  f
        =  F(right + 1)  −  F(left)
```

Apply constraint-relaxation rule: `F(B) = #{S : max(S) < B}`.

| Parameter | Value |
|-----------|-------|
| `f(B)` | subarrays with max `= B` |
| `F(B)` | subarrays with max `< B` |
| side | F |
| operation | Integral (bridge) |
| monoid | `(ℤ, +)`, group |

**Phase 2:**

```python
def num_subarray_bounded_max(nums, left, right):
    def F(B):                                  # subarrays with max < B
        total = 0
        run = 0
        for x in nums:
            run = run + 1 if x < B else 0
            total += run
        return total
    return F(right + 1) - F(left)
```

**Phase 3:** Prefix-difference is already used (the FTC step). No mutation, no parametrized family. Phase 2 is final. `O(n)`.

### VII.3 LC 209 Minimum Size Subarray Sum (F-side Inversion)

**Problem.** Positive-integer `nums` and `target`. Find shortest subarray with sum `≥ target`.

**Phase 1:**

Subarray sum `= F[q] − F[p]` for prefix sum `F`. The question is "smallest `q − p` with `F[q] − F[p] ≥ target`." This is the F-side trigger: the question involves a sum over a window.

For each `q`, the optimal `p` is `F_hi(F[q] − target)` over `[0, q)`. Since `nums > 0`, `F` is monotone, so `F_hi` is well-defined.

| Parameter | Value |
|-----------|-------|
| `f(i)` | `nums[i]` (raw data) |
| `F(j)` | `F[j] = Σ_{i < j} nums[i]` (prefix sum), monotone |
| side | F |
| operation | Inversion (per pivot `q`) |
| adjoint | `F_hi` ("largest `p`") |

**Phase 2:**

```python
from bisect import bisect_right

def min_subarray_len(target, nums):
    n = len(nums)
    F = [0] * (n + 1)
    for j in range(n):
        F[j + 1] = F[j] + nums[j]

    best = n + 1
    for q in range(1, n + 1):
        # largest p < q with F[p] <= F[q] - target
        # bisect_right gives smallest insertion point keeping F sorted
        p = bisect_right(F, F[q] - target, 0, q) - 1
        if p >= 0:
            best = min(best, q - p)
    return 0 if best > n else best
```

`O(n log n)`.

**Phase 3:** As `q` increases, `F[q] − target` increases (monotone), so the optimal `p` is monotone in `q`. **Layer-2 trigger: sliding window.** `O(n log n) → O(n)`:

```python
def min_subarray_len(target, nums):
    n = len(nums)
    F = [0] * (n + 1)
    for j in range(n):
        F[j + 1] = F[j] + nums[j]

    best = n + 1
    p = 0
    for q in range(1, n + 1):
        while F[q] - F[p] >= target:
            best = min(best, q - p)
            p += 1
    return 0 if best > n else best
```

License stated: "answer-parameter `p(q)` is monotone in `q` because `F` is non-decreasing."

### VII.4 LC 315 Count of Smaller Numbers After Self (Running F)

**Problem.** For each `i`, count `j > i` with `nums[j] < nums[i]`.

**Phase 1:**

`f(v) =` running count distribution of seen values (as we scan right-to-left).
`F(v) =` running CDF = "count of seen values strictly below `v`."

Per step: query `F(nums[i])` (count of seen values `< nums[i]`), then update `f(nums[i]) += 1`.

| Parameter | Value |
|-----------|-------|
| `f` | running count distribution, mutates |
| `F` | running CDF (strictly below) |
| side | F |
| operation | Evaluation (per step) |
| monoid | `(ℤ, +)`, group (counts live in `ℕ`, but the prefix-difference needs the inverses of `ℤ`) |

**Phase 2:** (slow baseline using `RunningF` template)

```python
def count_smaller(nums):
    counts = [0] * len(nums)
    seen = {}
    for i in range(len(nums) - 1, -1, -1):
        counts[i] = sum(c for v, c in seen.items() if v < nums[i])
        seen[nums[i]] = seen.get(nums[i], 0) + 1
    return counts
```

`O(n × |seen|)` worst case. Correct, conceptually transparent.

**Phase 3:** Licensing signal "`f` mutates between F queries" → upgrade to BIT or `SortedList`:

```python
from sortedcontainers import SortedList

def count_smaller(nums):
    counts = [0] * len(nums)
    sl = SortedList()
    for i in range(len(nums) - 1, -1, -1):
        counts[i] = sl.bisect_left(nums[i])
        sl.add(nums[i])
    return counts
```

`O(n log n)`. In Python, `SortedList` is preferred over BIT due to C-level constants. License stated: "running F-side queries with point updates on `f`."

### VII.5 LC 327 Count of Range Sum (F-side Fiber)

**Problem.** Count subarrays whose sum lies in `[lower, upper]`.

**Phase 1:** A subarray sum is `F[j] − F[i]` for prefix sums `F` (`i < j`). Counting pairs with `F[j] − F[i] ∈ [lower, upper]` is, per pivot `j`, a **Fiber** on the prefix multiset: count prior `F[i]` in `[F[j] − upper, F[j] − lower]`. With negatives `F` is non-monotone, so the fiber is located by rank in a sorted multiset, not by binary search on a sorted array.

| Parameter | Value |
|-----------|-------|
| `f(i)` | `nums[i]` |
| `F(j)` | prefix sum `Σ_{i<j} nums[i]`, non-monotone |
| side | F |
| operation | Fiber (per pivot `j`), counted |
| monoid | `(ℤ, +)`, group |

**Phase 2:** the two-adjoint fiber is `bisect_right − bisect_left` on the multiset seen so far.

```python
from sortedcontainers import SortedList

def count_range_sum(nums, lower, upper):
    F = [0]
    for x in nums:
        F.append(F[-1] + x)
    seen = SortedList()
    count = 0
    for j in range(len(F)):
        # prior F[i] with F[j] - upper <= F[i] <= F[j] - lower
        count += seen.bisect_right(F[j] - lower) - seen.bisect_left(F[j] - upper)
        seen.add(F[j])
    return count
```

`O(n log n)`.

**Phase 3:** The multiset mutates between queries and the queries are order-statistic (the SortedList / merge-sort-with-counting rows). This is the F-side twin of LC 34: LC 34 is Fiber on a monotone `f`; this is Fiber on a non-monotone `F`, counted.

### VII.6 LC 2447 Number of Subarrays With GCD Equal to K (non-group Integral)

**Problem.** Count subarrays whose element-gcd equals `k`.

**Phase 1:** The aggregate is an **Integral** over `(ℤ≥0, gcd, 0)` — idempotent, no inverses, so no prefix-difference and no FTC route (Route 2 relaxation doesn't telescope for `gcd`). Count directly, using: over subarrays ending at a fixed right endpoint, the gcd takes only `O(log V)` distinct values (each leftward extension that changes the gcd at least halves it).

| Parameter | Value |
|-----------|-------|
| `f` | subarray gcd |
| side | f |
| operation | Integral (aggregate), counted at `= k` |
| monoid | `(ℤ≥0, gcd, 0)`, idempotent, **not** a group |

**Phase 2:** per-endpoint distinct-gcd compression.

```python
from math import gcd

def subarray_gcd_count(nums, k):
    count = 0
    prev = []                                  # (gcd, #subarrays) ending at previous index
    for x in nums:
        cur = []
        for g, c in [(x, 1)] + [(gcd(x, gv), cc) for gv, cc in prev]:
            if cur and cur[-1][0] == g:        # gcd non-increasing leftward -> equal values adjacent
                cur[-1] = (g, cur[-1][1] + c)
            else:
                cur.append((g, c))
        count += sum(c for g, c in cur if g == k)
        prev = cur
    return count
```

`O(n log V)`.

**Phase 3:** The non-group companion to the `(ℤ, +)` Integrals (LC 303, 795). With no inverse for `gcd`, neither prefix-difference nor the FTC constraint-relaxation route is available; the per-endpoint distinct-value structure is the idempotent-semigroup substitute (cf. the bitwise-OR exercise in `range-count-exercises.py`).

### VII.7 LC 2025 Maximum Number of Ways to Partition an Array (Running F, swept)

**Problem.** Array `nums`; you may change at most one element to `k`. A pivot `p` (`1 ≤ p < n`) is *balanced* when `sum(nums[:p]) == sum(nums[p:])`. Maximize the number of balanced pivots in the resulting array.

**Phase 1.** Two constructions stack.

*The values.* A pivot's balance is a prefix aggregate — the **F-side trigger**. With prefix sums `P(p) = Σ_{i<p} nums[i]`, define the **imbalance** `g(p) = leftSum − rightSum = 2·P(p) − total`. Balanced ⟺ `g(p) = 0`. `g` is an affine image of the prefix sum, non-monotone.

*The edit as a shift.* Changing index `j` by `d = k − nums[j]` does not rebuild `g`; it shifts each imbalance by a fixed amount depending only on which side of the pivot `j` lands (`total` moves by `d` too):

```
j on p's left  (j < p):   g(p) → g(p) + d   ⟹  balanced iff g(p) = −d
j on p's right (j ≥ p):   g(p) → g(p) − d   ⟹  balanced iff g(p) =  d
```

So one edit's payoff is a **point evaluation of the count distribution over imbalances**, taken on each side of `j`:

```
payoff(j)  =  #{p ≤ j : g(p) = d}  +  #{p > j : g(p) = −d}
           =  f_left(d)            +  f_right(−d)
```

where `f_left`, `f_right` are two running count distributions (the `RunningF` `f`) over pivots left / right of the sweep index `j`.

| Parameter | Value |
|-----------|-------|
| `f₀(i)` | `nums[i]` (raw) |
| `F₀(p)` | prefix sum `P(p)`; imbalance `g(p) = 2·P(p) − total`, non-monotone |
| `f` | count distribution over imbalances: `f(v) = #{p : g(p) = v}` (a `RunningF`) |
| side | F (the values are prefix aggregates; the count is the running distribution over them) |
| operation | Evaluation of `f` at a point (point mass, not a CDF), swept over the edit index `j` |
| monoid | `(ℤ, +)`, group |

**The point-mass query.** The query is `f(v)` — a point mass, not a CDF. That is `RunningF.f_eval`, and it is plain Layer-0 **Evaluation**: per §I.1 it requires *no* structure beyond the function itself, because `RunningF` stores `f` explicitly.

On this problem's value axis it *also* coincides with the width-1 Integral. In the half-open convention (§I.7) the singleton `{v}` is `[v, v + 1)`, so

```
f(v)  =  F_range(v, v + 1)  =  F(v + 1) − F(v)  =  ΔF(v)
```

by the discrete FTC — the `f = ΔF` relation of §I.5. **That identification is not universal**, and its two links carry different preconditions: `f(v) = ∫_{[v, v+1)} f` needs a *successor* on the value axis (it fails on a dense axis — with `f = {0.5: 1}`, `F_range(0, 1) = 1` but `f(0) = 0`) and holds for any monoid; `∫_{[v, v+1)} f = F(v+1) ⊖ F(v)` needs `Y` to be a *group* (it fails for `max` / `gcd` / `or`, where `F` is non-cancellative and no difference recovers `f`). Both hold here — integer imbalances, `(ℤ, +)` — so the FTC reading is available on top of the Evaluation reading, which is what makes the point read principled rather than a reach past the API.

**Phase 2:** literal `RunningF` translation — two distributions, rebuilt per `j`.

```python
def max_balanced_splits(nums, k):
    n = len(nums)
    P = [0] * (n + 1)
    for t in range(n):
        P[t + 1] = P[t] + nums[t]
    total = P[n]
    g = [2 * P[p] - total for p in range(1, n)]     # imbalance of pivot p is g[p - 1]

    def point(rf, v):                               # f(v) = F_range(v, v+1): the width-1 Integral
        return rf.F_range(v, v + 1)

    all_pivots = RunningF()
    for v in g:
        all_pivots.update(v)
    best = point(all_pivots, 0)                     # do-nothing: f(0)

    for j in range(n):
        left, right = RunningF(), RunningF()        # rebuilt from scratch — no incrementality yet
        for p in range(1, n):
            (left if p <= j else right).update(g[p - 1])
        d = k - nums[j]
        best = max(best, point(left, d) + point(right, -d))
    return best
```

`O(n²)`. Correct and transparent: every query is `RunningF.F_range` on a width-1 interval.

**Phase 3.** Two *independently* licensed moves — this problem needs both:

- **Opt 1 — Layer-2 scan (§I.6).** The partition boundary `j` advances monotonically, so as `j` steps forward **exactly one pivot migrates** from `right` to `left`. Replaces the per-`j` rebuild with two `update()` calls.
- **Opt 2 — point-mass read.** The query is always a half-open **singleton**, never a genuine threshold, so `F_range`'s `O(|f|)` scan collapses to `f_eval`'s `O(1)` hash read. Licensed by the Evaluation reading above, which needs no structure — the FTC identification is the *motivation*, not the license.

Together `O(n²) → O(n)`:

```python
def max_balanced_splits(nums, k):
    n = len(nums)
    P = [0] * (n + 1)
    for t in range(n):
        P[t + 1] = P[t] + nums[t]
    total = P[n]
    g = [2 * P[p] - total for p in range(1, n)]

    left, right = RunningF(), RunningF()
    for v in g:
        right.update(v)                             # every pivot starts right of j = 0
    best = right.f_eval(0)                          # do-nothing: f(0)          [Opt 2]

    for j in range(n):
        if j >= 1:                                  # pivot p = j migrates right → left  [Opt 1]
            v = g[j - 1]
            right.update(v, -1)
            left.update(v, +1)
        d = k - nums[j]
        best = max(best,
                   left.f_eval(d) + right.f_eval(-d))       # f_left(d) + f_right(−d)   [Opt 2]
    return best
```

Licenses stated: Opt 1 — "the sweep parameter `j` is monotone, so `answer(j)` is one scan with `O(1)` incremental state." Opt 2 — "the query is a point evaluation of `f`, which `RunningF` stores explicitly, so no scan over `f` is needed."

Migration leaves zero-count entries in `left.f` / `right.f`; `f_eval` reads those as absent, so pruning them is hygiene, not correctness. (`collections.Counter` is precisely `RunningF.f` with `__missing__` returning 0, and is the idiomatic stand-in once Opt 2 is applied.)

**The pairing with LC 315 (VII.4).** Both are `RunningF` over a non-monotone value axis; they diverge on *which* Phase-3 row applies. LC 315 evaluates the **CDF** (`F_eval`), `f` **mutates by point updates as data streams in**, and queries are **random-access** — so it upgrades to a **data structure** (BIT / SortedList). Here the underlying multiset of imbalances is **static** — only its *partition* at `j` moves, and monotonically, so each step is a single `±1` migration — and the query is a point mass rather than a threshold. So it upgrades to a **scan** plus an `O(1)` read, no data structure. Same template, opposite optimization rows: the data-structure upgrade and the scan upgrade are the two ways the framework pays for a non-monotone running distribution, selected by whether the query parameter is random-access or monotone.

**No parity special-casing.** `g(p) = 2·P(p) − total` is always an integer of fixed parity, so when `total + d` is odd the lookup keys `d` / `−d` miss every stored imbalance and contribute 0 automatically. Keying on the *raw* prefix `P(p)` instead of the centered imbalance would force an explicit `(total + d) even` guard to avoid a floor-division phantom key — the centering is what makes parity implicit.

---

## Part VIII — When the Framework Applies

### VIII.1 Cleanly within scope

- Sorted-array search problems (Inversion / Fiber on `f(i) = nums[i]`).
- Binary search on a synthetic monotone predicate — feasibility (LC 875, 1011, 410), slope direction (LC 162 Find Peak), or other constructed monotone quantity.
- Range sum / aggregate queries (Integral with group `Y`).
- Counting subarrays / subsequences with a property (Integral via FTC + constraint relaxation).
- Running CDF / count-distribution queries (F-side Evaluation with mutation) — including the swept, point-mass variant where the distribution is static and the sweep index is what moves, upgraded by a Layer-2 scan rather than a data structure (LC 2025, §VII.7).
- Fiber-counting on non-monotone `F` (with BIT / merge sort / SortedList).

### VIII.2 At the limit (formally in scope, speedup not framework-derived)

These problems fit the framework's *language* — they involve a Layer-0 op or an Integral — but use optimizations the framework doesn't predict from its standard licensing signals.

- `f` mutates *and* the Integral is non-trivial (e.g., LC 307 Range Sum Query — Mutable). The framework predicts segment tree, but the implementation specifics aren't framework-derived.
- Multi-dimensional generalizations (2D prefix sums, 2D BIT, sweep line). Framework applies pointwise but the geometric setup is auxiliary.
- Problems where the Tier-1 insight requires constructing a non-obvious synthetic predicate (e.g., LC 540 Single Element in Sorted Array — parity-based predicate). The Inversion template applies cleanly *once* the predicate is found; finding it is creative work outside the framework.
- **Linear-recurrence / matrix-exponentiation problems** (LC 70, 509, 552, 790, 935, 1220). These formally compute an Integral `⊕_{x ∈ [0, n)} f = Mⁿ` on the non-commutative monoid `(M_k, ·, I)` with constant `f = M`. But the speedup (binary lifting, `O(log n)` via repeated squaring) is licensed by `f` being constant — a structural property on `f` itself, not on `Y`. The categorical unification with FTC stops at "both are monoid-folds"; FTC's prefix-difference and binary lifting's doubling are different mechanisms exploiting different structures. These problems are framework-*adjacent*: in scope as instances of the Integral op, out of scope for any framework-derived speedup prediction.

- **Query-pattern / DP-convexity techniques.** Persistent segment trees (offline range order-statistics), parallel / offline binary search (many monotone queries resolved together), the Aliens / WQS / Lagrangian trick (monotonicity supplied by DP convexity plus a `λ`-penalty), and wavelet trees / fractional cascading (static Fiber-count with `O(1)` random access). Each is a Layer-0 or Integral operation whose speedup is licensed by the *query pattern* or by *DP convexity*, not by a property of `Y` or a Layer-2 monotone parameter — so the framework names the operation but not the speedup.

(LC 162 Find Peak is *not* at the limit: the slope predicate `nums[mid] < nums[mid+1]` is monotone, so the Inversion template applies directly. It belongs in Family B above — binary search on a synthetic predicate.)

### VIII.3 Outside scope

The framework does *not* cover:

- Greedy algorithms not reducible to monotone-predicate search.
- DP problems where the recurrence isn't a monotone function evaluation.
- Graph algorithms (except where binary search appears as a subroutine).
- String algorithms (KMP, suffix arrays, etc., except when binary search is layered on top).
- Problems where the central trick is invariant maintenance, sweep lines, or set decomposition.

The framework is *a* lens, not *the* lens. Many LC Hard problems combine binary search with other techniques; the framework names the binary-search part cleanly but doesn't subsume the rest.

---

## Part IX — Diagnosing Failure

When a student's code is wrong, three crisp questions:

1. **Phase 1 wrong?** Mis-identified `f`, side, operation, or adjoint. Symptom: code solves the wrong problem; even slow correctness fails.
2. **Phase 2 wrong?** Template applied incorrectly — wrong bounds, wrong predicate direction, wrong combine, off-by-one in the half-open convention. Symptom: small test cases give wrong answers despite the conceptual setup being right.
3. **Phase 3 wrong?** Applied an optimization without its licensing property. Symptom: Phase-2 code worked, optimized code doesn't.

A stuck student asks "which phase am I in?" The answer narrows the bug to a third of the surface area.

---

## Appendix — Open Questions for Feedback

The remaining open questions:

**Framing the framework:**

1. **[FEEDBACK]** Does the residual categorical apparatus — the adjoint triple `(f_lo, f, f_hi)` and the monoid-fold-over-interval Integral — earn its keep, or could the framework be presented purely operationally without categorical language and lose nothing pedagogically?
2. **[FEEDBACK]** Is the framing "Integral is a bridge that requires a monoid; the Layer-0 ops are pure-order" the right way to stratify the structure?

**Pedagogy:**

3. **[FEEDBACK]** Does the three-phase structure (Parameterize → Translate → Optimize) actually help students, or does it impose ceremony that fast learners would skip? The intent is to give stuck learners a diagnostic anchor.
4. **[FEEDBACK]** Is the "constraint-relaxation rule" (Route 2 in Part VI) named and explained well enough to be teachable as a routine antidifferentiation move, or does it still require an insight per problem?
5. **[FEEDBACK]** Is binary search inside `f_lo` / `f_hi` correctly framed as "the template body, not an optimization"? Some pedagogues introduce linear scan first.
6. **[FEEDBACK]** Does the FTC recognition moment in §I.5 and §VI actually land for students who already know continuous calculus, or does it require more scaffolding to bridge "antiderivative of `cos(x)`" to "antidifference of a count function"?

**Coverage:**

7. **[FEEDBACK]** Are there families of LC problems with binary-search flavor that the framework *should* cover but currently doesn't? (Genuine omissions, not just "the framework isn't universal.")
8. **[FEEDBACK]** Are there problems labeled in this document as in-scope that don't actually fit — i.e., where the framework's prescriptions are misleading?
9. **[FEEDBACK]** The "framework-adjacent" category (§VIII.2) currently lists matrix exponentiation / linear-recurrence problems as in-scope categorically but out-of-scope algorithmically. Are there other techniques that belong there — sparse-table over static idempotent aggregates with `O(1)` query, persistent segment trees, parallel binary search? The category is open-ended by design, but a working list would help reviewers see what's missing.

**Conventions:**

10. **[FEEDBACK]** Half-open `[a, b)` everywhere — does this hold up across worked examples, or are there cases where closed-interval prose is unavoidable and the convention should be relaxed?

**Optimizations:**

11. **[FEEDBACK]** Is the optimization-with-licensing-signal table complete for LC-scale problems, or are there common optimizations missing (e.g., parallel binary search, persistent data structures)?

---

## Reference Materials

- `ideas/binary-search/tutorial.md` — narrative tutorial form.
- `ideas/binary-search/three-phase-template.md` — the templates and pedagogy in standalone form.
- `ideas/binary-search/exercises.py` — Python implementations of the four cell templates with worked examples.
- `ideas/binary-search/cells-worked-examples.md` — earlier worked examples from the 2×2 framing.
- `ideas/binary-search/image-preimage-table.md` — formal categorical statements (Galois connection proof, adjoint triple).
- `recursion/README.md` — pedagogical model (templates with `_____`).
- `backtracking/README.md` — pedagogical model ("find the tree, translate it literally, then optimize").
- Graham, Knuth, Patashnik, *Concrete Mathematics*, ch. 2 — discrete calculus rules for symbolic antidifferentiation.

### External references

*Adjoint triple (§I.2).* nLab, *floor* and *adjoint string*. Backhouse, *An analysis of the calculational content of Galois connections*, LNCS 2297 (2002). Mu & Oliveira, *Programming from Galois Connections*, JLAP 81(6) (2012). Erné, *A Primer on Galois Connections* (1993). Ore, *Galois Connexions*, Trans. AMS 55 (1944). Davey & Priestley, *Introduction to Lattices and Order*, ch. 7.

*Finite calculus (§I.5, §VI.2).* Graham–Knuth–Patashnik, *Concrete Mathematics* §2.6. Boole, *A Treatise on the Calculus of Finite Differences* (1860); Jordan, *Calculus of Finite Differences* (1939). Rota–Kahaner–Odlyzko, *Finite operator calculus*, JMAA 42 (1973). PEGWiki, *Prefix sum array and difference array*.

*Range-query complexity (§I.4, Part V).* Yao, *Space–time trade-off for answering range queries*, STOC 1982. Alon & Schieber, *Optimal preprocessing for answering on-line product queries* (1987).

*Monotonicity of the optimum (Part V — the theory two pointers shadows).* Aggarwal, Klawe, Moran, Shor, Wilber, *Geometric applications of a matrix-searching algorithm* (SMAWK), Algorithmica (1987). Yao, *Efficient dynamic programming using quadrangle inequalities*, STOC 1980.

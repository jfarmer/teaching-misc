# Three-Phase Template for Binary Search Problems

A pedagogical structure for solving problems in the (monotone function, possibly with cumulative) family. Separates conceptual derivation from optimization so students don't try to write optimal code from the start.

## Contents

- [The pedagogy](#the-pedagogy)
- [Conventions](#conventions)
- [Phase 1 — Parameters](#phase-1--parameters)
- [Phase 2 — Templates](#phase-2--templates)
- [Phase 3 — Optimizations](#phase-3--optimizations)
- [Worked example: LC 875 Koko Eating Bananas](#worked-example-lc-875-koko-eating-bananas)
- [Worked example: LC 795 Number of Subarrays with Bounded Maximum](#worked-example-lc-795-number-of-subarrays-with-bounded-maximum)
- [Computing the antiderivative](#computing-the-antiderivative)
- [Diagnosing failure](#diagnosing-failure)

## The pedagogy

Borrowing from `recursion/README.md` (fill-in-the-blank templates) and `backtracking/README.md` ("find a tree, translate literally, then optimize"), every binary-search-flavor problem is solved in three phases:

1. **Parameterize.** From the problem, identify the framework parameters that select a template. *No code yet.*
2. **Translate.** Plug the parameters into the template. Write conceptually transparent code. *No optimizations.*
3. **Optimize.** For each optimization, name the structural property that licenses it, then apply.

Students should not be allowed to attempt (3) until they can produce (2) without thinking. The framework's value is making (1) and (2) mechanical, so the wheel-spinning is concentrated in (3) where it belongs.

## Conventions

**Half-open intervals `[a, b)` everywhere.** Specifically:

- `F(B) = Σ_{B' < B} f(B')` — cumulative *strictly below* `B`.
- Discrete FTC: `Σ_{B ∈ [a, b)} f(B) = F(b) − F(a)`. No off-by-one on the lower bound.
- A closed-interval question "sum over `[a, b]`" rewrites as the half-open "sum over `[a, b + 1)`", computed as `F(b + 1) − F(a)`.

The off-by-one lives on the *upper bound* (`+ 1`), not the lower bound (no `− 1` traps). This matches Python's `range(a, b)` and slicing, so code translates without mental gymnastics.

Read `F(B)` aloud as "**F-strictly-below-B**" wherever it appears in prose. The natural-language predicate `≤ B` becomes `< B + 1` in this convention.

## Phase 1 — Parameters

From the problem statement, name:

| Parameter | What it is | Possible values |
|-----------|------------|-----------------|
| `f` | The monotone function | (problem-specific — this is the Tier-1 insight) |
| **side** | Do we work with `f` or its antidifference `F`? | `f` / `F` |
| **operation** | Which Layer-0 op? | Evaluation / Inversion / Fiber / Integral |
| **adjoint** (if Inversion) | Low or high? | `f_lo` / `f_hi` |
| **monoid** (if Integral) | Aggregator on `Y` | `+`, `max`, `min`, `xor`, ... |

These choices select the template. They do *not* select an algorithm.

### Cheat sheet for picking the operation from the question wording

- "compute" / "evaluate" / "find the value at" → **Evaluation**
- "smallest/largest input with property" / "minimum/maximum threshold" → **Inversion**
- "first and last position" / "range of inputs matching" → **Fiber**
- "sum / aggregate / total over a range" → **Integral**

### Cheat sheet for picking the side

- Question asks about pointwise values of a function → `f`-side.
- Question involves a **sum/aggregate over a window or prefix** → `F`-side.
- Question involves a **running count above/below a threshold** → `F`-side (over the count distribution).

## Phase 2 — Templates

Each template is the most direct expression of its operation. `f_lo` and `f_hi` are *defined* on a monotone predicate, so binary search is the body of the Inversion template — evaluate at each midpoint and halve. Monotonicity is required per-operation (Inversion, Fiber), not globally; the FTC route below runs on non-monotone `f` (see `framework.md` §I.1).

```python
# --- EVALUATION ---
# Just apply f at a point. Whatever computing f means, do that.
def evaluate(f, x):
    return f(x)


# --- INVERSION (f_lo) ---
# Smallest x in [lo, hi) with predicate(x) True.
# Predicate must be monotone False -> True (the framework's premise).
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
# Slow on purpose. Optimization (prefix-difference) is in Phase 3.
def integral(f, a, b, combine, identity):
    acc = identity
    for x in range(a, b):
        acc = combine(acc, f(x))
    return acc
```

These are the "gospel scribe" versions: literal transcription of the framework. The `f_lo` / `f_hi` versions are already efficient because the Inversion templates presuppose a monotone predicate. The `integral` version is the slow baseline; Phase 3 may make it fast.

### Plus: the running-F template (when F evolves)

For problems where `f` changes between queries (running CDFs, count distributions, etc.), maintain `f` as a dict and compute `F` by summing on demand:

```python
# --- RUNNING-F EVALUATION ---
# f changes between queries via point updates; F is queried on demand.
class RunningF:
    def __init__(self):
        self.f = {}                            # maps value -> count (or other monoid element)

    def update(self, v, delta=1):              # point update on f
        self.f[v] = self.f.get(v, 0) + delta

    def f_eval(self, v):
        return self.f.get(v, 0)

    def F_eval(self, threshold):               # F(threshold) = sum f(v) for v < threshold
        return sum(c for v, c in self.f.items() if v < threshold)

    def F_range(self, lo, hi):                 # sum f(v) for v in [lo, hi)
        return sum(c for v, c in self.f.items() if lo <= v < hi)
```

This is `O(|f|)` per query — fine for small inputs, the right Phase-2 baseline.

## Phase 3 — Optimizations

Each optimization is licensed by a *specific* structural property. The student should be able to *point to the property* before applying the optimization.

| Optimization | Licensing signal | Replaces |
|--------------|------------------|----------|
| **Prefix sum + difference** | `(Y, combine)` has inverses (is a group) | Iterated `combine` in `integral` |
| **BIT / SortedList** | `f` mutates between queries on `F` | `O(|f|)` per query in `RunningF` |
| **Sliding window / two pointers** | Answer-parameter monotone in the sweep parameter, *and* the window statistic is retractable at the trailing edge (invertible / `O(1)`-removable) | Per-step search inside a scan |
| **Monotonic deque** | Window statistic is a selection under a total order on values (sliding max / min) — a dominated element can be dropped | Per-step search inside a scan |
| **Sparse table** | Static data, idempotent aggregate (max, min, gcd, or): overlapping halves give `O(1)` range queries | `O(log n)` per query on static idempotent data |
| **Merge sort with counting** | Batched Fiber-counting on non-monotone `F` | Streaming queries on a multiset |

Note that **binary search isn't listed** — it's already baked into the `f_lo` / `f_hi` templates, because those templates presuppose a monotone predicate. If you write `f_lo` or `f_hi` from the templates above, binary search is what you get.

Critically: **none of the optimizations below is automatic from the framework**. Each is a separate decision triggered by a structural property the student must notice. The framework gives the baseline; the student adds optimizations one at a time, each with a stated reason.

### Concrete substitutions

```python
# --- Optimization: prefix-sum Integral ---
# License: (Y, combine) is a group, with inverse(y).
class PrefixIntegral:
    def __init__(self, values, combine, inverse, identity):
        self.F = [identity]
        for v in values:
            self.F.append(combine(self.F[-1], v))
        self.combine = combine
        self.inverse = inverse

    def query(self, a, b):                     # aggregate over [a, b)
        return self.combine(self.F[b], self.inverse(self.F[a]))


# --- Optimization: running-F via Fenwick tree ---
# License: f mutates between F queries; (Y, combine) is a group.
# Replaces RunningF with O(log V) update + query.
# (Implementation skipped — standard BIT.)


# --- Optimization: two-pointer sliding window ---
# License: parametrized family answer(j) is monotone in j.
# Replaces the per-j search inside a scan.
def slide(predicate_for_j, n):
    # For each j, the optimal i(j) is non-decreasing.
    i = 0
    for j in range(n):
        while not predicate_for_j(i, j):
            i += 1
        yield (i, j)
```

## Worked example: LC 875 Koko Eating Bananas

**Problem.** Given `piles` (positive ints) and `h`, find the minimum eating speed `k` such that Koko can finish all piles in `h` hours, where time at speed `k` is `sum(ceil(p / k) for p in piles)`.

### Phase 1: parameters

| Parameter | Value | Why |
|-----------|-------|-----|
| `f` | `f(k) = sum(ceil(p / k) for p in piles)` | Recast "find min speed" as "for each speed, is it feasible?" The Tier-1 leap. |
| side | `f` | Threshold question, not aggregate. |
| operation | Inversion | "Minimum k with property." |
| adjoint | `f_lo` (on the feasibility predicate) | "Minimum." |

### Phase 2: faithful template translation

```python
from math import ceil


def f_lo(predicate, lo, hi):                   # Phase-2 template, unchanged
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_eating_speed(piles, h):
    def f(k):                                  # inner Evaluation
        return sum(ceil(p / k) for p in piles)

    def feasible(k):
        return f(k) <= h

    return f_lo(feasible, 1, max(piles) + 1)   # plug into Inversion template
```

This runs at full speed because binary search is baked into the template — `feasible` is monotone (faster speed never hurts), which is what the Inversion template needs. The conceptual structure — "find the smallest feasible speed" — is staring at you in plain prose.

### Phase 3: optimizations

Check each licensing signal:

- **Prefix-sum shortcut for the inner `f(k)`?** The inner `f` is a sum over piles with constant weight — an Integral whose weight covers all of the inner domain. Prefix-difference would give nothing.
  → **No license.**

- **Running F with mutation?** No — `f` isn't a mutating count distribution; it's a closed-form function of `k`.
  → **No license.**

- **Sliding window?** No outer parametrized family — just one binary search.
  → **N/A.**

- **Monotonic deque / merge sort?** N/A.

**No optimizations apply.** Phase 2 is the final code.

### Final code

The Phase-2 code above is already the optimal solution. Every piece is traceable:

- `f` — Phase 1, the kernel function.
- `feasible` — Phase 1, the predicate the operation thresholds on.
- `lo, hi = 1, max(piles) + 1` — Phase 1, domain of `f`.
- `f_lo` body — Phase 2 template (binary search is baseline, not an optimization).

## Worked example: LC 795 Number of Subarrays with Bounded Maximum

**Problem.** Given `nums` and integers `left` and `right`, count contiguous non-empty subarrays whose maximum element is in `[left, right]`.

This is the **Integral bridge** worked example, derived via discrete FTC.

### Phase 1: derive via FTC

**Step 1** — write the answer literally:

```
answer  =  Σ_S  [max(S) ∈ [left, right]]
```

**Step 2** — swap the order of summation; let `f` appear:

```
answer  =  Σ_S  Σ_B  [max(S) = B]  ·  [B ∈ [left, right]]
        =  Σ_{B ∈ [left, right + 1)}  f(B)             where  f(B) = #{S : max(S) = B}
```

The closed-interval `[left, right]` becomes half-open `[left, right + 1)` — the `+ 1` is the convention's off-by-one trade.

**Step 3** — recognize this as a discrete integral:

```
answer  =  ∫_{[left, right + 1)}  f(B)  dB
```

This is literally a discrete integral — same theorem, same structure as `∫_a^b f(x) dx` in continuous calculus, with sums in place of integrals and forward differences in place of derivatives. Reach for the calculus instinct: integrals are evaluated by finding an antiderivative and subtracting at the endpoints.

**Step 4** — apply discrete FTC. With `F` an antidifference of `f`:

```
answer  =  F(right + 1)  −  F(left)
```

**Step 5** — compute `F` via the **constraint-relaxation rule** (see [Computing the antiderivative](#computing-the-antiderivative)). Since `f(B)` is a sum of indicators on a level surface (`P(S) = B` with `P = max`), the antidifference is the same sum with the predicate relaxed:

```
F(B)  =  Σ_S  [max(S) < B]  =  #{S : max(S) < B}
```

**Step 6** — verify the relaxed predicate is easier. `max(S) < B` iff every element of `S` is `< B`. For each maximal run of length `L` of elements `< B`, there are `L(L + 1) / 2` subarrays inside. Linear scan with running run-length suffices.

Phase-1 parameter table:

| Parameter | Value |
|-----------|-------|
| `f(B)` | subarrays with max `= B` |
| `F(B)` | subarrays with max `< B` |
| side | F |
| operation | Integral (bridge) |
| monoid | `(ℤ, +)`, group |

### Phase 2: faithful template translation

```python
def num_subarray_bounded_max(nums, left, right):
    def F(B):                                  # subarrays with max < B
        total = 0
        run = 0
        for x in nums:
            run = run + 1 if x < B else 0
            total += run
        return total

    return F(right + 1) - F(left)              # discrete FTC
```

Each piece traceable:

- `F(B)` body — the relaxed-predicate count, computed by run-length scan.
- `F(right + 1) - F(left)` — the half-open FTC formula.

### Phase 3: optimizations

- **Prefix-sum Integral?** Already used — `F(right + 1) − F(left)` *is* the prefix-difference. The framework's group structure on `(ℤ, +)` licenses this; it's the template, not an optimization on top.
- **Running F?** No — only two `F` evaluations, computed from scratch each time. Precomputing `F` over all bounds would buy nothing for two queries.
- **Sliding window / monotonic deque?** No outer parametrized family.

No additional optimizations apply. Phase 2 is the final code. `O(n)` total.

### What the student "invents"

Just the algebraic move at Step 2 (swap sums; let `f` appear). Everything after is rule-driven:

- Step 3: recognize a sum as a discrete integral. (Naming.)
- Step 4: apply discrete FTC. (Rule.)
- Step 5: apply the constraint-relaxation rule. (Rule.)
- Step 6: spot that the relaxed predicate has clean run-length structure. (Routine.)

The framework gives the student a *derivation route* rather than requiring an insight about which `f` to invent. The Tier-1 insight collapses to "rewrite the answer as a sum, then mechanically antidifferentiate."

## Computing the antiderivative

When FTC fires at Phase 1, the next subproblem is "find `F` with `ΔF = f`." Three routes, in increasing order of how often they apply for typical problems:

### Route 1 — Symbolic rules (closed-form `f`)

If `f(B)` is a closed-form expression in `B`, apply the discrete-calculus rules. The forward difference is `Δf(B) = f(B + 1) − f(B)`; the antidifference `Σ` is its inverse.

| `f(B)` | `F(B)` (any antidifference; add a constant for the general one) | Name |
|--------|-----------------------------------------------------------------|------|
| `1` | `B` | Constant rule |
| `B^(n) = B(B−1)(B−2)…(B−n+1)` (falling factorial) | `B^(n+1) / (n + 1)` | Power rule |
| `c^B` (with `c ≠ 1`) | `c^B / (c − 1)` | Exponential rule |
| `Δg(B) · h(B + 1)` | `g(B) · h(B) − Σ g(B) · Δh(B)` | Discrete integration by parts (Abel summation) |
| Linear combinations of the above | Same linear combinations | Linearity |

Closed-form `f` is rare in LC problems but standard in pure-math / combinatorial settings. Reference: Graham–Knuth–Patashnik, *Concrete Mathematics*, ch. 2.

### Route 2 — Constraint relaxation (counting `f`)

**The most common case for LC.** If `f(B) = Σ_S [P(S) = B]` for some property `P` on objects `S`, then

```
F(B)  =  Σ_S  [P(S) < B]                       (half-open: F is "strictly below B")
```

**Antidifference relaxes the predicate from `= B` to `< B`.**

*Why.* The indicator decomposes:

```
[P(S) = B]  =  [P(S) < B + 1]  −  [P(S) < B]
```

Summing over `S`:

```
f(B)  =  G(B + 1)  −  G(B)  =  ΔG(B)           with  G(B) = Σ_S [P(S) < B]
```

Hence `G` is an antidifference of `f`. Choose `F = G`.

The rule always gives a valid antiderivative. The useful pedagogical question is: **is the relaxed predicate easier to evaluate than the original `= B` predicate?**

| Original `f(B)` predicate | Relaxed `F(B)` predicate | Easier? |
|--------------------------|--------------------------|---------|
| `max(S) = B` | `max(S) < B` | Yes — "all elements < B," run-length scan |
| `|S| = B` | `|S| < B` | Often yes |
| `sum(S) = B` | `sum(S) < B` | Sometimes — depends on `S` structure |
| `min(S) = B` | `min(S) < B` | Yes — "some element < B" |
| `S contains v` | trivially same | No — predicate doesn't shift on a value bound |

Route 2 is the first thing to try for "count objects on a level surface" problems. The rule is named: **relax `= B` to `< B`**.

### Route 3 — Combinatorial bijection (last resort)

When neither rule fits, find a direct combinatorial interpretation of `F(B)` and a custom algorithm. This is real cleverness. But if you've gotten this far, you've at least narrowed the problem to "compute one specific cumulative quantity" rather than "solve the whole problem."

### The student game

When you've written the answer as `Σ_{B ∈ [a, b)} f(B)`, FTC demands an `F` with `ΔF = f`. Three things to try, in order:

1. **Is `f` closed-form in `B`?** Apply Route 1.
2. **Is `f` a count of indicators `[P(S) = B]`?** Apply Route 2 — relax `= B` to `< B`.
3. **Neither?** Decompose `f` linearly, or invoke Route 3.

For most LC problems where FTC fires at all, Route 2 settles it.

## Diagnosing failure

When a student's code is wrong, the three phases give three crisp questions:

1. **Phase 1 wrong?** Mis-identified the kernel, the side, the operation, or the adjoint. Symptom: the code is solving the wrong problem; even slow correctness fails.
2. **Phase 2 wrong?** Template applied incorrectly — wrong bounds, wrong predicate direction, wrong combine. Symptom: small test cases give wrong answers despite the conceptual setup being right.
3. **Phase 3 wrong?** Applied an optimization without its licensing property. Symptom: Phase-2 code worked, optimized code doesn't.

The point of the structure: a stuck student can be asked "which phase are you in?" and the answer narrows the bug to a third of the surface area.

## Summary

Three phases, three artifacts:

| Phase | Artifact | Goal |
|-------|----------|------|
| 1 | A filled-in parameter table | Identify what you're computing |
| 2 | Transparent code from the template | Verify correctness on small inputs |
| 3 | Optimized code with licensed moves | Achieve required complexity |

Permission to write slow code at Phase 2 is the pedagogical move. The framework gives the *what*; optimization gives the *how fast*. Mixing the two obscures both.

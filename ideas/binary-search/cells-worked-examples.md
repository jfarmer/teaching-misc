# Worked examples: one LC problem per cell

For each of the four cells of the adjoint-triple table, a canonical LeetCode problem analyzed through the categorical lens. For each: the functor `f : Λ → Y`, the cell the algorithm lives in, and what the other cells / adjoints would compute.

The four cells:

|               | **Image / forward** (`f`) | **Preimage / inverse** (`f_lo`, `f_hi`) |
|---------------|---|---|
| **Point**     | `f(λ)` | `f_lo(y)` (lower adjoint) or `f_hi(y)` (upper adjoint) |
| **Range**     | `f([a, b])` aggregated | `f⁻¹([y₁, y₂]) = [f_lo(y₁), f_hi(y₂)]` |

The adjoint triple `f_lo ⊣ f ⊣ f_hi` underlies all four cells.

---

## Problem A: (Image, Point) — LC 50 Pow(x, n)

**Statement.** Compute `x^n` for real `x` and integer `n`.

### Setting up the functor

- `Λ = ℤ` (exponent space).
- `Y = ℝ` (real values).
- `f : Λ → Y`, `f(n) = x^n`.
- Monotonicity: monotone non-decreasing for `x ≥ 1`, monotone non-increasing for `0 < x < 1`. The framework's monotonicity assumption is needed for the *preimage* cells.

### Where the algorithm lives

`f(n)` at a specific `n`. **(Image, Point)** cell.

The efficiency comes from fast exponentiation in `O(log |n|)`, exploiting the recursive identity `f(2k) = f(k)²`, `f(2k + 1) = x · f(k)²`. This is structural recursion on the binary representation of `n` — not binary search, but with the same `O(log n)` flavor.

### What the other cells / adjoints would compute

| Cell | Operation | Useful for |
|---|---|---|
| **(Image, Point)** | `f(n) = x^n` | **LC 50** |
| **(Image, Range)** | `Σ_{i=a}^{b} x^i` (geometric series) | Geometric-sum problems; closed-form `(x^{b+1} − x^a) / (x − 1)` |
| **(Preimage, Point), lower** | `f_lo(y) = ⌈log_x y⌉` (smallest `n` with `x^n ≥ y`) | Discrete logarithm; "smallest exponent reaching threshold" |
| **(Preimage, Point), upper** | `f_hi(y) = ⌊log_x y⌋` (largest `n` with `x^n ≤ y`) | Same flipside |
| **(Preimage, Range)** | Range of `n` with `x^n ∈ [y₁, y₂]` | Geometric-progression range queries |

The adjoint of `f(n) = x^n` is the **discrete logarithm**. For positive `x > 1` over computable reals, this is `⌈log_x y⌉` and is computable in `O(log)` via binary search on `n`. So LC 50's (Image, Point) and "discrete log" (Preimage, Point) are dual problems on the same functor.

---

## Problem B: (Image, Range) — LC 303 Range Sum Query Immutable

**Statement.** Given an immutable integer array `nums`, support queries `sumRange(left, right)` = `Σ nums[left..right]`.

### Setting up the functor

- `Λ = {0, 1, ..., n}` (extended index space).
- `Y = ℤ` (integer sums).
- `F : Λ → Y`, `F(i) = Σ_{j < i} nums[j]` (prefix sum, `F(0) = 0`).

`F` is monotone non-decreasing iff every `nums[i] ≥ 0`. For general arrays, `F` is just a function; (Image, *) cells work regardless, but (Preimage, *) cells require monotonicity to be well-defined.

### Where the algorithm lives

```
sumRange(l, r) = F(r + 1) − F(l)
```

**(Image, Range)** cell with subtraction as the aggregator — inclusion-exclusion on the cumulative function. Precompute `F` in `O(n)` once; each query is `O(1)`.

### What the other cells / adjoints would compute (assuming non-negative array for monotonicity)

| Cell | Operation | LC problem |
|---|---|---|
| **(Image, Point)** | `F(i)` = prefix sum up to index `i` | Internal primitive of LC 303 |
| **(Image, Range)** | `F(r + 1) − F(l)` = sum on `[l, r]` | **LC 303** |
| **(Preimage, Point), lower** | `F_lo(s)` = smallest `i` with prefix sum `≥ s` | **LC 209 Minimum Size Subarray Sum** (with non-negative entries) — shortest prefix reaching a threshold |
| **(Preimage, Point), upper** | `F_hi(s)` = largest `i` with prefix sum `≤ s` | "Largest prefix not exceeding budget" — capacity-planning problems |
| **(Preimage, Range)** | Range of `i` with prefix sum in `[s₁, s₂]` | "How many indices have prefix sum in this range?" — quantile / windowing |

**The same functor `F` supports both LC 303 and LC 209.** Switching from "sum in a fixed range" (Image, Range) to "smallest prefix length reaching a target" (Preimage, Point) just changes which cell of the table you query. The decision oracle (`F(i)`) is shared.

For LC 303 with **arbitrary integer arrays** (allowing negatives), `F` is no longer monotone, and the (Preimage, *) cells become ill-defined. But (Image, Range) `F(r + 1) − F(l)` still gives the right answer — range sum doesn't need monotonicity, only the prefix-sum identity. So LC 303 sits cleanly in (Image, Range) regardless of monotonicity; the full framework appears only when `F` happens to be monotone.

---

## Problem C: (Preimage, Point) — LC 35 Search Insert Position

**Statement.** Given a sorted array `nums` of distinct integers and a target, return the index where target should be inserted (leftmost index with `nums[i] ≥ target`).

### Setting up the functor

- `Λ = {0, 1, ..., n}` (index space, extended for past-the-end).
- `Y = ℤ ∪ {+∞}` (values, with sentinel at `n`).
- `f : Λ → Y`, `f(i) = nums[i]` for `i < n`; `f(n) = +∞`.
- `f` is monotone non-decreasing because `nums` is sorted.

### Where the algorithm lives

`f_lo(target) = min{i : f(i) ≥ target}` — **(Preimage, Point), lower adjoint**. Direct binary search.

### What the other cells / adjoints would compute

| Cell | Operation | LC problem |
|---|---|---|
| **(Image, Point)** | `f(i) = nums[i]` | Trivial array access |
| **(Image, Range)** | Aggregate over `[l, r]` | LC 303 if the entries were summed |
| **(Preimage, Point), lower** | `f_lo(target)` | **LC 35** |
| **(Preimage, Point), upper** | `f_hi(target)` = rightmost index with value `≤ target` | "Find the largest element `≤ target`" — `bisect_right(nums, target) − 1` |
| **(Preimage, Range)** | `[f_lo(t₁), f_hi(t₂)]` | LC 34 (with `t₁ = t₂ = target`) — see Problem D |

For distinct sorted `nums`, `f_lo(target) = f_hi(target) + 1` if target is absent; `f_lo(target) = f_hi(target)` if target is present. The two adjoints either coincide (target in the array) or sandwich the insertion point (target absent). Both correctly characterize the position.

---

## Problem D: (Preimage, Range) — LC 34 Find First and Last Position of Element

**Statement.** Given a sorted array `nums` (with duplicates allowed) and a target, find the first and last index where target appears. Return `[-1, -1]` if absent.

### Setting up the functor

Same as LC 35:
- `Λ = {0, 1, ..., n − 1}` (index space).
- `Y = ℤ` (values).
- `f : Λ → Y`, `f(i) = nums[i]`. Monotone non-decreasing (with duplicates allowed).

### Where the algorithm lives

We want the interval of indices where `f(i) = target`, which is `[f_lo(target), f_hi(target)]` (when target is in the image).

**(Preimage, Range)** cell — two separate (Preimage, Point) queries, one to each adjoint.

```python
from bisect import bisect_left, bisect_right
from typing import List

def search_range(nums: List[int], target: int) -> List[int]:
    lo = bisect_left(nums, target)            # f_lo(target)
    if lo == len(nums) or nums[lo] != target:
        return [-1, -1]
    hi = bisect_right(nums, target) - 1       # f_hi(target)
    return [lo, hi]
```

### What the other cells / adjoints would compute

| Cell | Operation | LC problem |
|---|---|---|
| **(Image, Point)** | `f(i) = nums[i]` | Array access |
| **(Image, Range)** | Counting / sum over `[l, r]` | LC 303 if values were summed |
| **(Preimage, Point), lower** | `f_lo(target)` = first occurrence | LC 35 (returns just lo) |
| **(Preimage, Point), upper** | `f_hi(target)` = last occurrence | "Find last occurrence" — half of LC 34 |
| **(Preimage, Range)** | `[f_lo(target), f_hi(target)]` | **LC 34** |

### A derived quantity: the count

The number of occurrences of `target` in `nums` is `f_hi(target) − f_lo(target) + 1` (if present, else 0). A (Preimage, Range) → derived count.

Equivalently, defining the count functor `C(t) = |{i : nums[i] ≤ t}|` (monotone non-decreasing in `t`), the count of `target` in `nums` is `C(target) − C(target − 1)`. That's an **(Image, Range)** operation on `C`. Two different functors, two different cells, same answer — `C ∘ f⁻¹` factors the count two ways.

---

## Synthesis: one functor, four problems

The same monotone functor `f : Λ → Y` supports a suite of related questions. Here's the full table mapped to LC problems:

| Cell | Operation on `f` | LC problem | Algorithm |
|---|---|---|---|
| **(Image, Point)** | `f(λ)` | LC 50 Pow(x, n) | Fast exponentiation |
| **(Image, Range)** | `f(b) − f(a)` (or sum, etc.) | LC 303 Range Sum Query | Prefix sum, O(1) per query |
| **(Preimage, Point), lower** | `f_lo(y)` | LC 35 Search Insert Position | Binary search (`bisect_left`) |
| **(Preimage, Point), upper** | `f_hi(y)` | "Last occurrence" (half of LC 34) | Binary search (`bisect_right − 1`) |
| **(Preimage, Range)** | `[f_lo(y₁), f_hi(y₂)]` | LC 34 First and Last Position | Two binary searches |

Every cell has a canonical LC problem. The four problems span the table cleanly, and the underlying structure — a monotone functor and its two adjoints — is shared.

## What the framework gives a student

The diagnostic on a new binary-search-flavored problem becomes:

1. **What's the functor `f : Λ → Y`?** — identify the input space, output space, and the (usually monotone) function being interrogated.
2. **Which cell does the question live in?** — image vs. preimage, point vs. range.
3. **If (Preimage, *), which adjoint?** — lower (`bisect_left`) or upper (`bisect_right`).
4. **What's the implementation strategy within that cell?** — direct evaluation, prefix sum, binary search, two binary searches.

Once the cell is identified, the algorithm is mechanical. The creative work is identifying `f` and the cell.

## Shared functors across problems

The framework also makes visible **when two LC problems share a functor**:

- **LC 35 and LC 34** both use `f(i) = nums[i]` on a sorted array; they differ only in cell ((Preimage, Point) vs. (Preimage, Range)).
- **LC 303 and LC 209** both use prefix sum `F`; they differ in cell ((Image, Range) vs. (Preimage, Point)).
- **LC 50 and discrete log** both use `f(n) = x^n`; they differ in direction (Image vs. Preimage).
- **LC 875 (Koko) and "k-th smallest feasible speed"** both use the feasibility predicate; they differ in cell ((Preimage, Point) vs. (Preimage, Range) or related).
- **LC 287 (Find Duplicate) and "k-th smallest value with count ≤ k"** both use the count functor `c(v)`; they differ in cell.

Recognizing shared functors is a generalization skill that goes beyond memorizing patterns. Two problems that look completely different at the surface may share the same functor and differ only in which cell is queried.

## Pedagogy

For an experienced programmer learning the framework:

1. **Start with vanilla binary search** — LC 35 — and identify the functor explicitly. Realize that `bisect_left` *is* the lower adjoint `f_lo`.
2. **Generalize to range queries** — LC 34 — and see that `bisect_right - 1` is the upper adjoint `f_hi`. Both adjoints together give (Preimage, Range).
3. **Cross to (Image, Range)** — LC 303 — and recognize that prefix sums and inclusion-exclusion are the forward-direction cousins of binary search.
4. **Cross to (Image, Point)** — LC 50 — and realize that even direct function evaluation has algorithmic structure when the function has form (recursion on binary representation, etc.).
5. **Then start asking, on each new problem: "what's the functor and which cell?"** — and the parametric template falls out.

The framework is structural. It gives the student a stable conceptual frame in which every binary-search-flavored algorithm is a move on a monotone functor `f` and its two adjoints. New problems become exercises in functor-and-cell identification.

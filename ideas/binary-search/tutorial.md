# A theory-grounded template for binary search and its cousins

## A tour bus tutorial for high-leverage problem-solving

---

## What you'll come away with

By the end of this tutorial:

- A **single conceptual frame** that covers binary search, "binary search on the answer," prefix sums, sliding windows, and inclusion-exclusion — all unified.
- A **diagnostic template** for new problems: identify the structure, fill the slots, write 5 lines of code.
- The ability to **recognize shared structure** across problems that look different on the surface.
- Enough vocabulary to explain *why* your algorithm works, beyond "it's binary search."

You won't learn new algorithms here. You'll get a deeper handle on the algorithms you already know, and pattern-matching on novel problems will get much faster.

---

## The abstractions you'll use (and why you're more familiar with them than you think)

Three ideas. All simpler than they sound.

### 1. A monotone function

A **function `f`** is a black box: you give it an input `λ`, it returns an output `f(λ)`. (We use `λ` ("lambda") instead of `x` because we'll use it for "parameter" or "candidate input." Just a name.)

A function is **monotone non-decreasing** if it never goes backwards: as `λ` grows, `f(λ)` grows or stays the same.

Examples you already know:

- A sorted array, viewed as a function from index → value: `f(i) = nums[i]`. Sorted means monotone.
- The prefix sum of a non-negative array: `F(i) = sum of nums[0..i-1]`. Adding non-negative things only makes it bigger.
- "Can Koko finish all bananas in H hours at speed K?" as a function of K. A faster speed only makes finishing easier — once true, stays true.

You've been using monotone functions every time you've worked with sorted data, ranking systems, tax brackets, accumulators, or running totals. The math vocabulary just gives the property a name.

### 2. Image and preimage

When a function takes an input, you get an output. That's the **image** direction (forward).

You can also go backwards: given an output value, find the input(s) that produce it. That's the **preimage** direction (inverse).

You're already familiar with this every time you "look something up backwards":

- "Who has phone number 555-1234?" — preimage of a name-to-phone map.
- "What income puts me in the 22% tax bracket?" — preimage of an income-to-tax-rate map.
- "What index in a sorted array contains the value 42?" — preimage of a sorted array.

The vocabulary:

- `f(λ)`: the image of `λ` under `f` — what `λ` gets mapped to.
- `f⁻¹(y)`: the preimage of `y` — the set of `λ` that get mapped to `y`.

For monotone functions, `f⁻¹(y)` is either empty, a single point, or a contiguous interval (because of monotonicity — if both `λ₁` and `λ₂` map to `y`, then so does everything between them).

### 3. Point vs. range

Any query you make about a function is either about **one input** or **a range of inputs**.

- "What's the value at index 5?" — point query.
- "What's the sum of values from index 3 to 7?" — range query.

This isn't an arbitrary distinction. It comes from the structure of *totally ordered sets* (sets where every pair of elements is comparable, like the integers). On such a set, the only "shapes" that respect the order are points and intervals. (Quick proof later — for now, just take it that these are the natural query shapes.)

You could ask about disjoint sets like "indices 3, 7, and 12" — but that's just three point queries combined. There's no genuinely third "shape" beyond point and range.

---

## The goal: a template grounded in this theory

Here's what we're building toward:

> **For any monotone function `f : Λ → Y`, every algorithmic question you can ask reduces to one of four primitives.**

The four primitives form a 2×2 table:

|               | **Image (forward)** `f` | **Preimage (inverse)** `f⁻¹` |
|---------------|-------------------------|------------------------------|
| **Point**     | `f(λ)` — evaluate at a single input | `f_lo(y)` or `f_hi(y)` — find the input that produces a target output |
| **Range**     | aggregate `f` over an interval of inputs | find the interval of inputs producing outputs in a target range |

Pick a cell, plug in `f`, write a few lines of code. That's the whole framework. Different LeetCode problems live in different cells with different `f`, but they all use the same template.

---

## The high-level situation

To use this template, you need to identify four ingredients in your problem:

1. **An input space `Λ`** — totally ordered. Could be array indices, candidate answers, time steps, integer values, anything.
2. **An output space `Y`** — could be values, booleans, counts, sums.
3. **A monotone function `f : Λ → Y`** — the relationship between input and output. *This is the creative part.*
4. **A query** — which cell of the table is being asked?

Most LC binary-search problems have these four ingredients hidden in the problem statement. The job of the framework is to pull them out.

---

## The logical possibilities (and why they're the logical possibilities)

Let me pin down what's actually forced here. The *shape* axis (point/range) is a genuine theorem; the *direction* axis (image/preimage) is a useful arrangement with a built-in asymmetry, not a second theorem.

The argument has two parts:

### Part 1: Why two directions

A function `f : Λ → Y` gives you exactly two ways to ask questions:

- **Forward (image)**: given `λ`, compute `f(λ)`.
- **Backward (preimage)**: given `y`, find `λ` such that `f(λ) = y`.

There's no third direction. The function is a relationship between `Λ` and `Y`; you're either querying from one side or the other. Forward and backward exhaust the options.

### Part 2: Why two shapes

When you query, you're asking about some subset of inputs (or outputs). What subsets are "natural" on a totally ordered set?

**Theorem.** On a totally ordered set `Λ`, a subset `S ⊆ Λ` is called **convex** (or "interval-shaped") if whenever it contains two elements, it contains everything between them. The convex subsets of `Λ` are exactly:

- The empty set
- Singletons `{λ}` (points)
- Intervals like `[a, b]`, half-rays like `[a, ∞)`, or the whole set

That's it. Every convex subset is determined by **at most two endpoints**.

**Why convex?** Convex subsets are the ones that respect the order. Non-convex subsets like `{1, 3, 5, 7}` ignore the ordering — they treat `Λ` as if it were just a bag of elements. The whole point of working with a totally ordered set is to use the order; convex subsets are the ones that do.

**The point/range stratification.** Among non-degenerate convex subsets:

- **1 endpoint**: a singleton (`a = b`) — this is a "point" query.
- **2 endpoints**: an interval (`a < b`) — this is a "range" query.

These are the only two non-trivial cases. Empty set and whole set are degenerate (they don't localize the query at all).

### Putting it together

```
two directions (image, preimage) × two shapes (point, range) = four cells
```

The **point/range** split is a genuine theorem: the order-convex subsets of a chain are exactly points and intervals (above), so there's no third shape. The **image/preimage** split isn't symmetric in the same way — there's one forward map `f` but *two* adjoints (`f_lo`, `f_hi`), so "preimage" is really two operations and the clean 2×2 is a convenient arrangement, not a second theorem. Four cells is the right working picture, with the direction axis understood as the one map `f` plus its two adjoints.

---

## Each cell, with a code template

### Cell 1: (Image, Point) — evaluate `f` at a single input

```python
def query(λ):
    return f(λ)
```

Trivial in the simplest case (just a function call). Interesting when computing `f` itself is non-trivial — fast exponentiation, dynamic programming, recursion.

### Cell 2: (Image, Range) — aggregate `f` over an interval

The most common implementations:

**Inclusion-exclusion** (when you have a cumulative version `F`):

```python
def query(a, b):
    return F(b + 1) - F(a)
```

**Prefix sum / precomputation**:

```python
# Precompute once
F = [0] * (n + 1)
for i in range(n):
    F[i + 1] = F[i] + values[i]

# Each query is O(1)
def query(a, b):
    return F[b + 1] - F[a]
```

**Sliding window** (when the range moves incrementally):

```python
# Maintain a running aggregate as the window slides
window_total = sum(values[:k])
for i in range(k, n):
    window_total += values[i] - values[i - k]
    # answer for window ending at i
```

### Cell 3: (Preimage, Point) — find the input for a target output

This is binary search.

```python
def f_lo(y):
    """Smallest λ such that f(λ) >= y."""
    lo, hi = 0, len(Λ)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if f(mid) >= y:
            hi = mid
        else:
            lo = mid + 1
    return lo
```

This computes the **lower** adjoint: smallest `λ` whose image reaches `y`.

For the **upper** adjoint (largest `λ` whose image stays at or below `y`), it's symmetric:

```python
def f_hi(y):
    """Largest λ such that f(λ) <= y."""
    lo, hi = -1, len(Λ) - 1
    while lo < hi:
        mid = lo + (hi - lo + 1) // 2  # round up
        if f(mid) <= y:
            lo = mid
        else:
            hi = mid - 1
    return lo
```

(This is a round-up variant of the upper adjoint; `framework.md` and the `.py` files use an equivalent `res`-sentinel form — same `f_hi(y) = max{λ : f(λ) ≤ y}`.)

In Python's `bisect` module:

- `bisect_left(arr, target)` = `f_lo(target)`
- `bisect_right(arr, target) - 1` = `f_hi(target)`

### Cell 4: (Preimage, Range) — find the interval of inputs for a target output range

Two binary searches:

```python
def query_range(y1, y2):
    lo = f_lo(y1)        # smallest λ with f(λ) >= y1
    hi = f_hi(y2)        # largest λ with f(λ) <= y2
    return (lo, hi)
```

---

## Worked examples

Four LC problems, one per cell, written as parallel parameterizations of the four templates above. Code lives in [`exercises.py`](./exercises.py); read it alongside this section.

The file uses the same names across all four cells (`lam`, `y`, `lo`, `hi`, `mid`, `f`, `feasible`, `F`) so the structural similarity is visible. Each cell appears as: **template with `_____` slots**, then **one fully-filled LC example** showing what the slots become.

Read the cells in this order — the central case first, then the degenerate companions:

| Cell | Problem | What's filled in |
|------|---------|-----------------|
| **Cell 3 (Preimage, Point)** | LC 875 Koko Eating Bananas | `lo, hi = 1, max(piles) + 1`; predicate is `feasible(k) = total_hours(k) ≤ h`. |
| **Cell 4 (Preimage, Range)** | LC 34 First and Last Position | `f(i) = nums[i]`; preimage of `target` is `[f_lo(target), f_lo(target+1)−1]`. |
| **Cell 2 (Image, Range)** | LC 303 Range Sum (Immutable) | identity = `0`; combine = `+`; inverse = `−`; query = `F[b+1] − F[a]`. |
| **Cell 1 (Image, Point)** | LC 1011 Capacity to Ship (eval-only) | `f(cap) = days_needed(weights, cap)` via scan-and-pack — exactly the `f` that the full LC 1011 (Cell 3) inverts. |

The Cell 1 / Cell 3 pairing isn't an accident: Cell 3 always inverts a Cell 1 family. The `feasible` you write inside any "binary search on the answer" problem *is* a Cell 1 evaluation, just packaged as a predicate.

The test harness at the bottom of `exercises.py` includes a cross-cell coherence check: the Cell 3 inversion of `days_needed` recovers the LC 1011 answer.

---

## The diagnostic for new problems

When you see a new problem with monotone-feeling structure:

1. **What's the input space `Λ`?** Array indices? Candidate answers? Possible thresholds?
2. **What's the output space `Y`?** Values? Booleans? Counts?
3. **What's `f`?** What monotone function relates `Λ` to `Y`?
4. **Which cell is the question asking about?**
   - "Compute the value at this specific input" → (Image, Point)
   - "Compute the aggregate over a range of inputs" → (Image, Range)
   - "Find the input that produces a target output" → (Preimage, Point)
   - "Find the range of inputs producing target outputs" → (Preimage, Range)
5. **Code up the cell's template, plug in `f`.**

Most of the time, the creative work is in step 3 (identifying `f`) and step 4 (recognizing the cell). The implementation is mechanical.

---

## Exercises

For each problem, identify: (a) the input space `Λ`, (b) the output space `Y`, (c) the monotone function `f`, (d) the cell. Then code it up.

### Easier — straight binary search ((Preimage, Point))

1. **LC 704 Binary Search.** Given a sorted array and target, return the index of target or -1.
2. **LC 35 Search Insert Position.** Sorted distinct array; find where target would be inserted.
3. **LC 278 First Bad Version.** API tells you `isBadVersion(v)`; find the first bad version. *(Hint: `f(v) = isBadVersion(v)` is monotone — once bad, stays bad.)*

### Medium — binary search on the answer ((Preimage, Point) with constructed `f`)

4. **LC 875 Koko Eating Bananas.** *(Already worked above — try writing it yourself before peeking.)*
5. **LC 1011 Capacity to Ship Packages Within D Days.** Find the minimum ship capacity to ship all packages in D days. *(Hint: `f(C) = "feasible at capacity C in D days?"` is monotone in C.)*
6. **LC 410 Split Array Largest Sum.** Split into k or fewer subarrays; minimize the largest sum. *(Hint: `f(M) = "can we split with no part exceeding M?"` is monotone in M.)*
7. **LC 1283 Find the Smallest Divisor Given a Threshold.** *(Hint: `f(d) = sum of ceil(nums[i] / d)` is monotone — non-increasing in d. Negate or flip the predicate.)*
8. **LC 1482 Minimum Number of Days to Make m Bouquets.** *(Hint: `f(d) = "can we make m bouquets after d days?"` is monotone in d.)*

### Trickier — value-space search ((Preimage, Point) with non-obvious `f`)

9. **LC 287 Find the Duplicate Number.** Array of n+1 integers in [1, n] with one duplicate. *(Hint: search the value space; `c(v) = count(nums[i] ≤ v)` is monotone, and pigeonhole tells you when `c(v) > v` first happens.)*
10. **LC 540 Single Element in a Sorted Array.** Every element appears twice except one. *(Hint: parity invariant — pairs start at even indices before the singleton; binary search on the boundary.)*

### Range queries ((Preimage, Range))

11. **LC 34 First and Last Position.** *(Already worked above.)*
12. **LC 1351 Count Negative Numbers in a Sorted Matrix.** Each row sorted decreasingly. Count negative numbers. *(Hint: per row, `f(j) = "is matrix[i][j] negative?"` is monotone; find the boundary.)*

### Aggregation queries ((Image, Range))

13. **LC 303 Range Sum Query — Immutable.** *(Already worked above.)*
14. **LC 1109 Corporate Flight Bookings.** Apply range increments efficiently. *(Hint: difference array, then prefix sum.)*
15. **LC 560 Subarray Sum Equals K.** Count subarrays with sum exactly k. *(Hint: prefix sums + hash map of counts; this is "image range" applied via inclusion-exclusion at a finer grain.)*

### Subtler / mixed cells

16. **LC 162 Find Peak Element.** Find any local maximum in an unsorted array. *(Hint: the slope predicate `nums[i] < nums[i+1]` is monotone — true then false across the peak — so bisect on it directly.)*
17. **LC 4 Median of Two Sorted Arrays.** *(Hard; binary search on partition position. `f(i) = "is partition (i, j) valid?"` for forced `j`.)*

---

## Going deeper (optional)

If you want to dig further, the framework I described has a precise mathematical name:

- **`f` and `f_lo`** form a **Galois connection** (also called an **adjunction**) — the order-theoretic / categorical formalization of "binary search inverts a monotone function."
- The pair `(f, f_lo, f_hi)` is an **adjoint triple** — the middle map (`f`) is both a "right adjoint" of `f_lo` and a "left adjoint" of `f_hi`.
- The four cells of the table correspond to **point and range queries on a chain (totally ordered set)**, which is the simplest case of a **lattice**.
- Generalizing to richer ordered structures (partial orders, lattices in higher dimensions) gives you the wider field of **discrete convex analysis** and **order theory**.

You don't need any of this to use the framework. But knowing it's there makes the framework feel grounded — it's not folklore, it's a real piece of mathematics. Look up "Galois connection" if you want to see how the same picture appears in computer science (databases, abstract interpretation), pure math (logic, topology), and category theory.

---

## What you should be able to do now

By the end of this tutorial, you should:

- See the 2×2 table when looking at any monotone-feeling LC problem.
- Reach for the right cell quickly: "this is asking for the smallest input where condition holds → (Preimage, Point), use binary search."
- Recognize when two LC problems share the same underlying `f` but differ in cell: LC 35 and LC 34 share `f(i) = nums[i]`; LC 303 and LC 209 share the prefix-sum `F`.
- Articulate why your code works, beyond "it's binary search": "I'm computing `f_lo(y)` for the monotone predicate `f`."

The framework is structural. It doesn't add new tricks — it organizes the tricks you already know into a coherent story. New problems become exercises in functor-and-cell identification, and the implementation falls out.

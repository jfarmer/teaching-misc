"""
Binary Search Exercises — Parallel Templates by Cell
=====================================================

Every monotone-function query lives in one of four cells:

                    Image (forward)         Preimage (inverse)
    Point           Cell 1: f(lam)          Cell 3: f_lo(y) / f_hi(y)
    Range           Cell 2: aggregate       Cell 4: preimage interval

Each cell has a single TEMPLATE.  Each LC problem in a cell is a
parameterization of its template — fill in the slots.

This file gives you, per cell:

  1. The template with _____ slots (analog of foldr for lists).
  2. One fully-worked LC example showing the slots filled in.

Names are kept identical across cells so the parallel structure is visible:

    lam, y         input parameter (lambda) and output value
    f(lam)         the monotone function
    lo, hi, mid    search bounds in Cell 3
    feasible       monotone predicate in Cell 3 (f(lam) >= y, packaged)
    F              prefix / cumulative version of f in Cell 2
    f_lo, f_hi     Galois adjoints (smallest / largest lam with given image)

Read in this order: Cell 3 (the actual binary search) is the central case;
Cells 4, 2, 1 are progressively-degenerate companions.
"""


# =============================================================================
# CELL 3 — (Preimage, Point):  f_lo(y) = smallest lam with f(lam) >= y
# =============================================================================
#
# This IS binary search.  The lower Galois adjoint of a monotone f.
#
# TEMPLATE
# --------
#
# def f_lo(y):
#     lo, hi = _____, _____            # domain bounds for lam
#     while lo < hi:
#         mid = lo + (hi - lo) // 2
#         if _____:                    # is f(mid) >= y?  (monotone predicate)
#             hi = mid
#         else:
#             lo = mid + 1
#     return lo
#
# Slots:   bounds on lam,  the monotone predicate "f(mid) >= y"

# WORKED EXAMPLE — LC 875 Koko Eating Bananas
# -------------------------------------------
# lam = eating speed k.  y = h hours allowed.
# f(k) = total hours needed at speed k.  Monotone non-increasing in k.
# We invert the inequality so "feasible" reads as f(k) <= h, equivalent to
# binary-searching for the smallest k where the predicate flips False -> True.

def min_eating_speed(piles, h):
    def feasible(k):
        return sum((p + k - 1) // k for p in piles) <= h

    lo, hi = 1, max(piles) + 1           # bounds for lam (speed k), half-open
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if feasible(mid):                # the monotone predicate
            hi = mid
        else:
            lo = mid + 1
    return lo


# =============================================================================
# CELL 4 — (Preimage, Range):  f^{-1}(y) = interval of lam with f(lam) == y
# =============================================================================
#
# Two calls to Cell 3, since the preimage of a single value y in a monotone
# function is the half-open interval [f_lo(y), f_lo(y+1)).
#
# TEMPLATE
# --------
#
# def preimage(y):
#     left  = f_lo(_____)              # smallest lam with f(lam) >= y
#     right = f_lo(_____) - 1          # largest  lam with f(lam) <  y+1, i.e. <= y
#     if _____:                        # validity: did anything actually map to y?
#         return _____                 # sentinel for "no preimage"
#     return (left, right)
#
# Slots:   the two y-values (y and y+1),  validity check,  empty-preimage sentinel

# WORKED EXAMPLE — LC 34 First and Last Position of Element in Sorted Array
# -------------------------------------------------------------------------
# lam = array index i.  y = target value.
# f(i) = nums[i].  Monotone non-decreasing because nums is sorted.

def search_range(nums, target):
    def f_lo(y):
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] >= y:
                hi = mid
            else:
                lo = mid + 1
        return lo

    left = f_lo(target)                  # smallest i with nums[i] >= target
    right = f_lo(target + 1) - 1         # largest i with nums[i] <= target; == f_hi(target) for integer values
    if left > right:                     # validity: target absent
        return [-1, -1]                  # empty-preimage sentinel
    return [left, right]


# =============================================================================
# CELL 2 — (Image, Range):  aggregate of f over [a, b]
# =============================================================================
#
# Precompute a cumulative version F.  Answer each range query by inverting
# the aggregator (subtraction for sums, division for products, gcd-of-prefixes
# for gcds, etc.) on F[b+1] and F[a].
#
# TEMPLATE
# --------
#
# def build_prefix(vals):
#     F = [_____]                      # identity element for the aggregator
#     for x in vals:
#         F.append(_____)              # extend F by combining F[-1] with x
#     return F
#
# def range_query(F, a, b):
#     return _____                     # invert the aggregator on F[b+1], F[a]
#
# Slots:   identity,  combine step,  inverse-of-combine

# WORKED EXAMPLE — LC 303 Range Sum Query (Immutable)
# ---------------------------------------------------
# lam = array index i.  y = prefix sum value.
# F(i) = sum of nums[0..i-1].  Aggregator = addition; identity = 0; inverse = subtraction.

def build_prefix_sum(nums):
    F = [0]                                          # identity for addition
    for x in nums:
        F.append(F[-1] + x)                          # extend prefix: combine via +
    return F


def sum_range(F, a, b):
    return F[b + 1] - F[a]                           # invert + on F[b+1], F[a]


# =============================================================================
# CELL 1 — (Image, Point):  compute f(lam) directly
# =============================================================================
#
# This is the degenerate cell — no search, no inversion, just evaluation.
# Many Cell-1 problems share a "scan-and-accumulate" shape (the same shape
# `feasible` has inside Cell 3, since Cell 3 inverts a Cell 1 family).
#
# TEMPLATE (scan-and-accumulate flavor)
# -------------------------------------
#
# def f(items, lam):
#     state = _____                    # initial state
#     for x in items:
#         if _____:                    # would extending state by x violate lam?
#             state = _____            # close the current chunk, start a new one
#         else:
#             state = _____            # absorb x into the current chunk
#     return _____                     # extract answer from final state
#
# Slots:   initial state,  the violation predicate (parameterized by lam),
#          chunk-close update,  chunk-absorb update,  final extraction.

# WORKED EXAMPLE — LC 1011 Capacity to Ship (eval-only variant)
# -------------------------------------------------------------
# lam = ship capacity cap.  y = number of days needed.
# f(cap) = greedy days-to-ship at the given capacity.  Monotone non-increasing
# in cap.  This is exactly the f that LC 1011 (Cell 3) inverts: "smallest cap
# with days_needed(cap) <= D".

def days_needed(weights, cap):
    days = 1                                         # initial state: 1 open day
    load = 0                                         #                empty
    for w in weights:
        if load + w > cap:                           # w would overflow current day
            days += 1                                # close it, open the next
            load = w                                 # new day starts with w
        else:
            load += w                                # absorb w into current day
    return days


# =============================================================================
# TEST HARNESS
# =============================================================================

if __name__ == "__main__":
    # Cell 3 — Koko (LC 875)
    assert min_eating_speed([3, 6, 7, 11], 8) == 4
    assert min_eating_speed([30, 11, 23, 4, 20], 5) == 30
    assert min_eating_speed([30, 11, 23, 4, 20], 6) == 23

    # Cell 4 — First/Last Position (LC 34)
    assert search_range([5, 7, 7, 8, 8, 10], 8) == [3, 4]
    assert search_range([5, 7, 7, 8, 8, 10], 6) == [-1, -1]
    assert search_range([], 0) == [-1, -1]

    # Cell 2 — Range Sum (LC 303)
    F = build_prefix_sum([-2, 0, 3, -5, 2, -1])
    assert sum_range(F, 0, 2) == 1
    assert sum_range(F, 2, 5) == -1
    assert sum_range(F, 0, 5) == -3

    # Cell 1 — days_needed (LC 1011 eval)
    assert days_needed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 15) == 5
    assert days_needed([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 55) == 1
    assert days_needed([3, 2, 2, 4, 1, 4], 6) == 3

    # Cross-cell coherence: Cell 3 inverts the Cell 1 family.
    # Smallest cap with days_needed(cap) <= 5 should match the Cell 3 answer.
    weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    D = 5
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if days_needed(weights, mid) <= D:
            hi = mid
        else:
            lo = mid + 1
    assert lo == 15  # the LC 1011 answer

    print("All cells pass.")

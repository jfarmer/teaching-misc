"""
Subarray-Count Exercises
A range count as a difference of two prefix queries
====================================================

THE PROBLEM
-----------
A range-count problem: given an array, count the contiguous subarrays whose
AGGREGATE -- max, sum, #distinct, ... -- lies in [lo, hi].

    e.g.  count the subarrays of [2,1,4,3] whose maximum is in [2,3]   ->  3

Brute force: an array of length n has n(n+1)/2 = O(n^2) subarrays. Computing
one subarray's aggregate is O(aggregate) work, so the whole scan is
O(aggregate * n^2). When the aggregate itself costs O(n) -- min, max, sum --
that is O(n^3). These exercises get it to O(n) or O(n log n).

THE MOVE
--------
We want to count the subarrays satisfying BOTH  lo <= aggregate  and
aggregate <= hi.  The issue: a valid subarray can contain sub-subarrays that
are invalid -- shrink the window and a smaller max can drop below lo; grow it
and the max can climb above hi. Validity survives neither growing nor shrinking
the window, so you cannot count incrementally by sliding one boundary.

Reduce the range query to a difference of two prefix queries. Define

    F(B) = the number of subarrays whose aggregate is < B        -- one bound

and the answer is

    count(lo <= aggregate <= hi)  =  F(hi + 1) - F(lo)

  ( F(hi + 1) counts the subarrays with aggregate <= hi;  F(lo) counts those
    with aggregate < lo;  their difference is exactly the band [lo, hi]. )

F has a SINGLE bound -- and a single bound is one a sliding window can chase.
That is the whole gain; computing F is the rest of the file. Reducing a range
to a difference of prefix queries is the prefix-sum trick, taken to the value
axis B: F is a running total, the answer its endpoint difference -- the
discrete fundamental theorem of calculus.

THE MAP -- 8 exercises in three groups (also the reading order)
---------------------------------------------------------------
  1-4   sliding-window skeleton   one shared shape; the four differ in four blanks
  5-6   skeleton exceptions       sum and OR -- each breaks the skeleton, differently
  7-8   point queries             an exact target (count == K), not a range

Exercises 1-6 are range queries; 7-8 are point queries.

HOW F IS COMPUTED -- the sliding-window skeleton
------------------------------------------------
Four of the six range F's are the SAME sliding window, inlined in each function
so the parallel is visible on the page. Each fills four blanks in this skeleton:

    def F(B):
        count = left = STATE = 0
        for right in range(len(nums)):
            ADD nums[right] to STATE
            while left <= right and VIOLATES:
                REMOVE nums[left] from STATE
                left += 1
            count += right - left + 1
        return count

Blanks:  STATE,  ADD,  VIOLATES,  REMOVE.   Compare exercises 1-4 side by side.

The skeleton is correct to use only when the window statistic (the STATE blank
above) has two properties -- call them its licensing conditions:
    (a) MONOTONE nondecreasing under window growth
    (b) INVERTIBLE -- supports O(1) removal of the leftmost element

    aggregate       (a) monotone?  (b) invertible?  F(B) computed by
    --------------  -------------  ---------------  --------------------------
    max             yes            yes              sliding-window skeleton
    min             yes            yes              sliding-window skeleton
    odds            yes            yes              sliding-window skeleton
    distinct        yes            yes              sliding-window skeleton
    sum             NO             --               prefix + order statistic
    bitwise OR      yes            NO               per-endpoint distinct values

The two exceptions fail the skeleton for DIFFERENT reasons:
  - sum fails (a): a negative element lowers the running sum.
  - OR  fails (b): OR is monotone but has no inverse -- can't un-OR an element.

POINT QUERIES -- the hash map for f(K)
--------------------------------------
count(aggregate == K) = F(K+1) - F(K) = f(K). For an exact target you do not
build F: a hash map of prefix VALUES (exercise 7, group Z) or prefix RESIDUES
(exercise 8, group Z/K) counts matching prior prefixes in O(1) -- f(K) directly,
O(n). The range case needs the heavier order-statistic structure because
"prefix in an interval" has no O(1) lookup; "prefix equals X exactly" does.

SEE ALSO -- adjacent genres deliberately NOT in this file
---------------------------------------------------------
Common LC genres of a DIFFERENT shape -- they do not fit "count subarrays vs a
bound," so they are out of scope here rather than overlooked:
  - Sum an aggregate OVER all subarrays (not count): monotonic stack /
    per-element contribution.            LC 907, LC 2104, LC 891
  - Count subarrays with a STRUCTURAL property of consecutive elements:
    run-length scan.                     LC 413 Arithmetic Slices
  - 2D -- count submatrices: fix a row pair, collapse to a 1D count.   LC 1074
"""

from sortedcontainers import SortedList


# =============================================================================
# EXERCISE 1 — max(subarray) in [lo, hi]                  [sliding-window skeleton]
# =============================================================================

def count_max_in_range(nums, lo, hi):
    """Count subarrays whose maximum is in [lo, hi].

    F(B) = count of subarrays with max < B  ==  subarrays with NO element >= B.
    STATE = bad = count of elements >= B in the window.
    """
    def F(B):
        count = left = bad = 0
        for right in range(len(nums)):
            bad += nums[right] >= B
            while left <= right and bad > 0:
                bad -= nums[left] >= B
                left += 1
            count += right - left + 1
        return count

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 2 — min(subarray) in [lo, hi]                  [sliding-window skeleton]
# =============================================================================

def count_min_in_range(nums, lo, hi):
    """Count subarrays whose minimum is in [lo, hi].

    F(B) = count of subarrays with min < B.  'min < B' is an EXISTS condition,
    so go via the complement: count(all elements >= B), then subtract.
    STATE = bad = count of elements < B in the window.
    """
    n = len(nums)
    total = n * (n + 1) // 2

    def F(B):
        count = left = bad = 0
        for right in range(len(nums)):
            bad += nums[right] < B
            while left <= right and bad > 0:
                bad -= nums[left] < B
                left += 1
            count += right - left + 1
        return total - count                   # complement: min < B

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 3 — number of odd values in [lo, hi]           [sliding-window skeleton]
# =============================================================================

def count_odds_in_range(nums, lo, hi):
    """Count subarrays whose number of odd values is in [lo, hi].

    F(B) = count of subarrays with #odds < B.
    STATE = odds = count of odd elements in the window.
    """
    def F(B):
        count = left = odds = 0
        for right in range(len(nums)):
            odds += nums[right] % 2
            while left <= right and odds >= B:
                odds -= nums[left] % 2
                left += 1
            count += right - left + 1
        return count

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 4 — number of distinct values in [lo, hi]      [sliding-window skeleton]
# =============================================================================

def count_distinct_in_range(nums, lo, hi):
    """Count subarrays whose number of distinct values is in [lo, hi].

    F(B) = count of subarrays with #distinct < B.
    STATE = distinct, an explicit integer (bumped on a 0->1 frequency
    transition, dropped on 1->0). The freq map is auxiliary; same skeleton as
    the three above, the ADD/REMOVE blanks are just bulkier.
    """
    def F(B):
        count = left = distinct = 0
        freq = {}
        for right in range(len(nums)):
            x = nums[right]
            freq[x] = freq.get(x, 0) + 1
            if freq[x] == 1:                   # x just became present
                distinct += 1
            while left <= right and distinct >= B:
                y = nums[left]
                freq[y] -= 1
                if freq[y] == 0:               # y just became absent
                    distinct -= 1
                left += 1
            count += right - left + 1
        return count

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 5 — sum(subarray) in [lo, hi]        [EXCEPTION: fails licensing (a)]
# =============================================================================

def count_sum_in_range(nums, lo, hi):
    """Count subarrays whose sum is in [lo, hi]. (Handles negative values.)

    The running sum is NOT monotone under window growth -- a negative element
    lowers it -- so the sliding-window skeleton does not apply. Instead: a
    subarray's sum is prefix[j] - prefix[i], so F(B) counts pairs i < j with
    prefix[i] > prefix[j] - B, an order-statistic query over the multiset of
    prefix sums seen so far.
    """
    def F(B):
        seen = SortedList([0])                 # prefix sums seen so far
        prefix = 0
        count = 0
        for x in nums:
            prefix += x
            # subarray sum = prefix - seen[i] < B  <=>  seen[i] > prefix - B
            count += len(seen) - seen.bisect_right(prefix - B)
            seen.add(prefix)
        return count

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 6 — bitwise OR of subarray in [lo, hi]  [EXCEPTION: fails licensing (b)]
# =============================================================================

def count_or_in_range(nums, lo, hi):
    """Count subarrays whose bitwise OR is in [lo, hi].

    OR IS monotone under window growth (a | b >= a), but has NO INVERSE -- you
    cannot un-OR the leftmost element -- so the skeleton's REMOVE step is
    impossible. Instead exploit: for subarrays ending at a fixed right
    endpoint, the OR takes only O(log(max value)) distinct values. Maintain
    that compressed list of (or_value, #starts) per endpoint.
    """
    def F(B):
        count = 0
        ors = []                               # (or_value, #left-starts), this endpoint
        for x in nums:
            merged = [(x, 1)]                  # the length-1 subarray [right, right]
            for v, c in ors:
                nv = v | x
                if merged[-1][0] == nv:        # OR monotone -> equal values adjacent
                    merged[-1] = (nv, merged[-1][1] + c)
                else:
                    merged.append((nv, c))
            ors = merged
            count += sum(c for v, c in ors if v < B)
        return count

    return F(hi + 1) - F(lo)


# =============================================================================
# EXERCISE 7 — sum(subarray) exactly K            [POINT query: f(K) via hash map]
# =============================================================================

def count_sum_equals(nums, K):
    """Count subarrays whose sum is exactly K.  (LC 560 Subarray Sum Equals K.)

    This is the POINT case, not a range:
        count(sum == K)  =  F(K + 1) - F(K)  =  f(K)
    f(K) is the forward difference of F -- the discrete derivative at K.

    For an exact target you need not build F at all. A hash map of prefix-sum
    frequencies answers, for each j, "how many prior prefixes equal
    prefix[j] - K" in O(1) -- so f(K) directly, O(n). Compare the range case
    (count_sum_in_range), which needs an O(n log n) order-statistic structure
    because "prefix in an interval" has no O(1) lookup.
    """
    seen = {0: 1}                              # prefix sum 0 seen once (empty prefix)
    prefix = 0
    count = 0
    for x in nums:
        prefix += x
        count += seen.get(prefix - K, 0)       # prior i with prefix[j] - prefix[i] == K
        seen[prefix] = seen.get(prefix, 0) + 1
    return count


# =============================================================================
# EXERCISE 8 — sum(subarray) divisible by K       [POINT query in Z/K: hash map]
# =============================================================================

def count_sum_divisible(nums, K):
    """Count subarrays whose sum is divisible by K.  (LC 974 Subarrays Sums
    Divisible by K.)

    The SAME hash-map mechanism as count_sum_equals, but the aggregate lives
    in Z/K instead of Z: a subarray sum is divisible by K iff two prefix sums
    share a residue mod K. Hash map of RESIDUE frequencies; for each j, count
    prior prefixes with the same residue.

    Same mechanism, different group -- exact match of prefix VALUES (Z) becomes
    exact match of prefix RESIDUES (Z/K).
    """
    seen = {0: 1}                              # residue 0 seen once (empty prefix)
    residue = 0
    count = 0
    for x in nums:
        residue = (residue + x) % K
        count += seen.get(residue, 0)          # prior i with same residue => sum % K == 0
        seen[residue] = seen.get(residue, 0) + 1
    return count


# =============================================================================
# TEST HARNESS
# =============================================================================

if __name__ == "__main__":
    def all_subarrays(nums):
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n + 1):
                yield nums[i:j]

    def brute(nums, lo, hi, agg):
        """Reference: enumerate every subarray, check the aggregate directly."""
        return sum(1 for S in all_subarrays(nums) if lo <= agg(S) <= hi)

    def odd_count(S):
        return sum(1 for x in S if x % 2 == 1)

    def distinct_count(S):
        return len(set(S))

    def or_agg(S):
        r = 0
        for x in S:
            r |= x
        return r

    # Worked examples
    assert count_max_in_range([2, 1, 4, 3], 2, 3) == 3
    assert count_min_in_range([2, 1, 4, 3], 2, 3) == 3
    assert count_sum_in_range([2, 1, 4, 3], 2, 3) == 3
    assert count_odds_in_range([2, 1, 4, 3], 1, 2) == 8
    assert count_distinct_in_range([2, 1, 4, 3], 1, 2) == 7
    assert count_or_in_range([2, 1, 4, 3], 1, 3) == 4
    assert count_sum_equals([1, 1, 1], 2) == 2                      # LC 560
    assert count_sum_divisible([4, 5, 0, -2, -3, 1], 5) == 7        # LC 974

    test_arrays = [
        [2, 1, 4, 3],
        [5, 5, 5],
        [1, 2, 3, 4, 5],
        [3, 1, 4, 1, 5, 9, 2, 6],
        [-2, 5, -1, 3, -4],                    # negatives -- exercises sum cases
        [7],
    ]

    # Range queries: cross-check against brute force
    range_cases = [
        (count_max_in_range, max),
        (count_min_in_range, min),
        (count_sum_in_range, sum),
        (count_odds_in_range, odd_count),
        (count_distinct_in_range, distinct_count),
        (count_or_in_range, or_agg),
    ]
    for nums in test_arrays:
        for fn, agg in range_cases:
            values = [agg(S) for S in all_subarrays(nums)]
            for lo in range(min(values) - 1, max(values) + 2):
                for hi in range(lo, max(values) + 2):              # valid: lo <= hi
                    assert fn(nums, lo, hi) == brute(nums, lo, hi, agg), \
                        (fn.__name__, nums, lo, hi)

    # Point queries: cross-check against brute force
    for nums in test_arrays:
        sums = [sum(S) for S in all_subarrays(nums)]
        for K in range(min(sums) - 1, max(sums) + 2):
            expect = sum(1 for S in all_subarrays(nums) if sum(S) == K)
            assert count_sum_equals(nums, K) == expect, ("count_sum_equals", nums, K)
        for K in range(1, 8):
            expect = sum(1 for S in all_subarrays(nums) if sum(S) % K == 0)
            assert count_sum_divisible(nums, K) == expect, ("count_sum_divisible", nums, K)

    print("All subarray-count exercises pass.")

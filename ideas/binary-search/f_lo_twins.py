"""
Two f_lo twins — one skeleton, two domains.

Both problems reduce to the SAME generic call:

    answer = f_lo(feasible, lo, hi)          # smallest bound where a monotone predicate flips

The only thing that changes between a grid-geometry minimax and an array
shortest-window problem is the body of `feasible`. Same machinery, different
oracle — that is the whole point of juxtaposing them.

Shared Phase 1 (both):
    side       : f            (binary-search an answer value; no sum over a window)
    f          : f(x) = feasible(x)
    operation  : Inversion
    adjoint    : f_lo         (smallest x with predicate True; monotone False -> True)
    premise    : feasible monotone in x (more budget only helps)
"""

from collections import deque


# ============================================================================
# Generic Inversion templates (framework Part IV) — nothing problem-specific here
# ============================================================================
def f_lo(predicate, lo, hi):
    """Smallest x in [lo, hi) with predicate(x) True; predicate monotone False->True.
    Returns hi if no x satisfies it."""
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def f_hi(predicate, lo, hi):
    """Largest x in [lo, hi) with predicate(x) True; predicate monotone True->False.
    Returns lo - 1 if no x satisfies it."""
    res = lo - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if predicate(mid):
            res = mid
            lo = mid + 1
        else:
            hi = mid
    return res


# ============================================================================
# Twin A — Minimize Max Inconvenience  (add one data center)
# ============================================================================
# Phase 1
#   f(T)     : feasible(T) = can one new center make every cell within T of some center?
#   cue      : "minimize the MAXIMUM ..." (minimax) -> binary-search the bound T
#   adjoint  : f_lo  -> smallest feasible T
#   premise  : feasible monotone in T (a covering at T still covers at T+1)
#
#   answer = f_lo(feasible, 0, maxD + 1)
#
# feasible(T) is Evaluation of f. The framework only CALLS it; the geometry it
# rests on — a Manhattan ball is a box in rotated coords, so an intersection of
# balls is one box — is Tier-1 creative work, encapsulated in Region (below).
# ============================================================================
def minimize_max_inconvenience(grid):
    rows, cols = len(grid), len(grid[0])
    inconvenience = inconvenience_map(grid)        # baseline, computed once
    worst = max(max(row) for row in inconvenience)

    def uncovered_cells(T):
        """Cells the existing centers leave more inconvenienced than T — the new center must reach all of them."""
        return [(r, c) for r in range(rows) for c in range(cols) if inconvenience[r][c] > T]

    def placement_region(T):
        """Where one new center may sit to pull every uncovered cell within T:
        the intersection of the Manhattan balls of radius T around those cells."""
        region = Region.everywhere()
        for r, c in uncovered_cells(T):
            region = region.intersect(manhattan_ball(r, c, T))
        return region

    def feasible(T):
        """Can one new center hold the worst inconvenience to <= T?
        Yes iff some EMPTY cell lies in the placement region."""
        region = placement_region(T)
        return any(grid[r][c] == 0 and region.contains(r, c)
                   for r in range(rows) for c in range(cols))

    return f_lo(feasible, 0, worst + 1)


# ============================================================================
# Twin B — Minimum Size Subarray Sum  (positive nums; shortest window with sum >= target)
# ============================================================================
# Phase 1
#   f(L)     : feasible(L) = is there a length-L window with sum >= target?
#   cue      : "SHORTEST subarray ..." -> binary-search the answer LENGTH L
#   adjoint  : f_lo  -> smallest feasible L
#   premise  : feasible monotone in L (nums > 0, so longer windows only sum higher)
#
#   answer = f_lo(feasible, 1, n + 1)              # n + 1 sentinel = "no such subarray"
# ============================================================================
def min_subarray_len(target, nums):
    n = len(nums)

    def feasible(L):
        s = sum(nums[:L])                          # first length-L window
        if s >= target:
            return True
        for i in range(L, n):                      # slide it
            s += nums[i] - nums[i - L]
            if s >= target:
                return True
        return False

    best = f_lo(feasible, 1, n + 1)
    return 0 if best == n + 1 else best


# ============================================================================
# geometry for Twin A — the domain vocabulary feasible() is written against
# ============================================================================
class Region:
    """A set of grid positions, stored as an axis-aligned box in rotated coordinates
    u = r + c, v = r - c. Manhattan balls are boxes in these coordinates, and boxes
    are closed under intersection — which is why the geometry collapses to min/max
    on four numbers. An empty box (lo > hi) simply contains nothing."""

    def __init__(self, ulo, uhi, vlo, vhi):
        self.ulo, self.uhi, self.vlo, self.vhi = ulo, uhi, vlo, vhi

    @staticmethod
    def everywhere():
        inf = float("inf")
        return Region(-inf, inf, -inf, inf)

    def intersect(self, other):
        return Region(max(self.ulo, other.ulo), min(self.uhi, other.uhi),
                      max(self.vlo, other.vlo), min(self.vhi, other.vhi))

    def contains(self, r, c):
        u, v = r + c, r - c
        return self.ulo <= u <= self.uhi and self.vlo <= v <= self.vhi


def manhattan_ball(r, c, T):
    """All positions within Manhattan distance T of (r, c), as a Region."""
    u, v = r + c, r - c
    return Region(u - T, u + T, v - T, v + T)


def centers(grid):
    """The cells that already hold a data center."""
    return [(r, c)
            for r in range(len(grid))
            for c in range(len(grid[0]))
            if grid[r][c] == 1]


def neighbors(r, c, rows, cols):
    """The up/down/left/right cells that stay on the grid."""
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield nr, nc


def inconvenience_map(grid):
    """Each cell's inconvenience — the Manhattan distance to its nearest data center
    — found by flooding outward from every center at once (multi-source BFS). With no
    obstacles, step-distance from the nearest center is exactly Manhattan distance."""
    rows, cols = len(grid), len(grid[0])
    inconvenience = [[None] * cols for _ in range(rows)]

    frontier = deque()
    for r, c in centers(grid):
        inconvenience[r][c] = 0                  # a center inconveniences no one
        frontier.append((r, c))

    while frontier:
        r, c = frontier.popleft()
        for nr, nc in neighbors(r, c, rows, cols):
            if inconvenience[nr][nc] is None:    # first arrival comes via the nearest center
                inconvenience[nr][nc] = inconvenience[r][c] + 1
                frontier.append((nr, nc))
    return inconvenience


# ============================================================================
# verification
# ============================================================================
if __name__ == "__main__":
    import random

    # --- Twin A ---
    assert minimize_max_inconvenience([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == 2
    assert minimize_max_inconvenience(
        [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]) == 3

    def mmi_brute(grid):
        rows, cols = len(grid), len(grid[0])
        D = inconvenience_map(grid)
        best = max(max(row) for row in D)
        for pr in range(rows):
            for pc in range(cols):
                if grid[pr][pc] == 1:
                    continue
                worst = max(min(D[r][c], abs(r - pr) + abs(c - pc))
                            for r in range(rows) for c in range(cols))
                best = min(best, worst)
        return best

    random.seed(0)
    for _ in range(200):
        r, c = random.randint(1, 5), random.randint(1, 5)
        g = [[0] * c for _ in range(r)]
        cells = [(i, j) for i in range(r) for j in range(c)]
        for i, j in random.sample(cells, random.randint(1, max(1, r * c // 3))):
            g[i][j] = 1
        if all(v == 1 for row in g for v in row):      # need an empty cell to place on
            continue
        assert minimize_max_inconvenience(g) == mmi_brute(g)

    # --- Twin B ---
    assert min_subarray_len(7, [2, 3, 1, 2, 4, 3]) == 2
    assert min_subarray_len(11, [1, 2, 3, 4, 5]) == 3
    assert min_subarray_len(4, [1, 4, 4]) == 1
    assert min_subarray_len(100, [1, 1, 1]) == 0

    def msl_brute(target, nums):
        n = len(nums)
        best = n + 1
        for i in range(n):
            s = 0
            for j in range(i, n):
                s += nums[j]
                if s >= target:
                    best = min(best, j - i + 1)
                    break
        return 0 if best > n else best

    for _ in range(500):
        nums = [random.randint(1, 9) for _ in range(random.randint(1, 12))]
        target = random.randint(1, 40)
        assert min_subarray_len(target, nums) == msl_brute(target, nums)

    print("all checks passed")

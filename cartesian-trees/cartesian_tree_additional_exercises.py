"""More Cartesian tree exercises. Run this file to check the worked examples."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from random import Random

from monotonic_stack_cartesian import MOD, cartesian_tree


# LC 1130. Minimum Cost Tree From Leaf Values
#
# 1. Problem
# For positive leaf values in a fixed order, build a full binary tree
# with minimum cost. Each internal node costs the product of the
# largest leaf in each of its two subtrees.
#
# 2. Cartesian tree form
# Use a max-tree on the leaves. We can merge the smallest remaining
# leaf with its smaller dominating neighbor. That neighbor is its
# Cartesian parent, and the neighbor survives the merge.
#
# 3. Query
#     6       For [6, 2, 4], merge 2 with 4, then 4 with 6.
#      \      The two edges cost 2 * 4 + 4 * 6 = 32.
#       4
#      /
#     2
def minimum_cost_tree(a):
    t = cartesian_tree(a, key=lambda i: (-a[i], i))
    return sum(p.value * v.value for p, v in t.edges())


# LC 2281. Sum of Total Strength of Wizards
#
# 1. Problem
# Sum minimum strength times total strength over all nonempty
# contiguous groups of wizards. Return the result modulo 10^9 + 7.
#
# 2. Cartesian tree form
# In a min-tree, each group belongs to its leftmost minimum. For
# a node at k, the group starts in its left subtree or at k and ends
# in its right subtree or at k. Prefix sums give each group’s sum.
#
# 3. Query
#     2       In [2, 3], the groups owned by 2 are [2] and [2, 3].
#      \      Its contribution is 2 * (2 + 5) = 14.
#       3
def total_strength(a):
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    return sum(v.value * t.sum_interval_sums_with_lca(v) for v in t.nodes) % MOD


# LC 2866. Beautiful Towers II
#
# 1. Problem
# Choose positive tower heights within the given caps. Heights rise
# weakly to a peak, then fall weakly. Maximize their sum.
#
# 2. Cartesian tree form
# Fix a peak k. Each tower can be as tall as the lowest cap between
# it and k, the value of their lowest common ancestor in the min-tree.
#
# 3. Query
#     3       For caps [5, 3, 4], a peak at 3 gives [3, 3, 3].
#    / \      Moving the peak to 5 raises its one tower by 2.
#   5   4     Compare the sum for every peak.
def beautiful_towers(a):
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    return max(t.lca_sums(), default=0)


# Codeforces 448C. Painting Fence
#
# 1. Problem
# Paint adjacent unit-width planks of the given heights. A stroke
# covers one vertical column or one unbroken horizontal row. Find the
# fewest strokes.
#
# 2. Cartesian tree form
# In a min-tree the root is the height shared by every plank in its
# subtree. Above that height the left and right runs are independent.
#
# 3. Query
#     1       For [2, 1, 2], try three vertical strokes, or one
#    / \      horizontal stroke and one stroke on each side.
#   2   2     Take the cheaper choice at each node.
def painting_fence(a):
    t = cartesian_tree(a, key=lambda i: (a[i], i))

    def cost(v, left, right):
        baseline = v.parent.value if v.parent else 0
        return min(t.subtree_size(v), v.value - baseline + left + right)

    return t.fold_subtrees(cost, 0).get(t.root, 0)


# LC 1944. Number of Visible People in a Queue
#
# 1. Problem
# For each person, count the people visible to their right. Heights
# are distinct. Everyone between a visible pair must be shorter than
# both people in the pair.
#
# 2. Cartesian tree form
# In a max-tree the shorter people visible from a node are the left
# spine of its right subtree. The first taller person to its right is
# also visible and blocks everyone beyond them.
#
# 3. Query
#      8      In [6, 2, 4, 8], 6 sees 2 and 4 along that spine,
#     /       then 8. Its answer is 3.
#    6
#     \
#      4
#     /
#    2
def visible_people(a):
    t = cartesian_tree(a, key=lambda i: (-a[i], i))
    return [
        sum(1 for _ in t.left_spine(v.right))
        + int(t.first_ancestor_to_right(v) is not None)
        for v in t.nodes
    ]


# LC 3113. Number of Subarrays Where Boundary Elements Are Maximum
#
# 1. Problem
# Count nonempty subarrays whose first and last values both equal
# the maximum of the subarray.
#
# 2. Cartesian tree form
# In a max-tree the endpoints must have the same value as their
# lowest common ancestor. Every edge on the path between them then
# joins equal values. Group the nodes connected by those edges.
#
# 3. Query
#     3       For [3, 1, 3], the two 3s give three endpoint pairs,
#      \      including the two singletons. The 1 gives one more.
#       3
#      /
#     1
def boundary_maximum_subarrays(a):
    t = cartesian_tree(a, key=lambda i: (-a[i], i))
    return sum(s * (s + 1) // 2 for s in t.equal_value_component_sizes())


# All-points weighted bottleneck sums
#
# 1. Problem
# For each position k, sum mass[j] * f(minimum from j to k) over j.
# Include both endpoints of the interval.
#
# 2. Cartesian tree form
# The interval minimum is the value of the lowest common ancestor
# of j and k in the min-tree. When k moves from parent to child, only
# the mass inside that child’s subtree changes its contribution.
#
# 3. Query
#     2       For [2, 5] with masses [1, 3] and f(x) = x, the sum
#      \      at 2 is 4 * 2 = 8. At 5 add 3 * (5 - 2), giving 17.
#       5
def bottleneck_sums(a, f=lambda x: x, masses=None):
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    return t.lca_sums(
        weight=lambda v: f(v.value),
        mass=lambda v: 1 if masses is None else masses[v.idx],
    )


# LC 2334. Subarray With Elements Greater Than Varying Threshold
#
# 1. Problem
# Return any length k for which some subarray of length k has all
# values greater than threshold / k. Return -1 if none exists. The
# input values are positive.
#
# 2. Cartesian tree form
# Each min-tree node gives the widest interval it owns as minimum.
# For a fixed minimum, using that full width maximizes minimum * k.
#
# 3. Query
#     4       For [8, 4, 6] and threshold 10, the root gives
#    / \      4 * 3 > 10, so length 3 works.
#   8   6
def valid_subarray_size(a, threshold):
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    return next(
        (t.subtree_size(v) for v in t.nodes if v.value * t.subtree_size(v) > threshold),
        -1,
    )


# LC 1504. Count Submatrices With All Ones / LC 85. Maximal Rectangle
#
# 1. Problem
# In a binary matrix, count the all-ones rectangles and find the
# largest area among them.
#
# 2. Cartesian tree form
# Fix the bottom row. Each column’s height is its consecutive run of
# ones ending here. For each column interval, its min-tree minimum
# gives the number of possible rectangle heights.
#
# 3. Query
#     1       With heights [2, 1], the intervals have minima 2, 1,
#    /        and 1. That gives four rectangles ending on this row.
#   2         Maximize height times subtree size for the largest area.
def histogram_statistics(matrix):
    if not matrix or not matrix[0]:
        return 0, 0
    heights = [0] * len(matrix[0])
    count = largest = 0
    for row in matrix:
        heights = [h + 1 if int(x) else 0 for h, x in zip(heights, row)]
        t = cartesian_tree(heights, key=lambda i: (heights[i], i))
        count += sum(v.value * t.count_intervals_with_lca(v) for v in t.nodes)
        largest = max(largest, max(v.value * t.subtree_size(v) for v in t.nodes))
    return count, largest


def count_submatrices(matrix):
    return histogram_statistics(matrix)[0]


def maximal_rectangle(matrix):
    return histogram_statistics(matrix)[1]


# LC 2818. Apply Operations to Maximize Score
#
# 1. Problem
# Choose up to k different subarrays. Each contributes the value with
# the most distinct prime factors, taking the earliest on ties. Maximize
# the product, then return it modulo 10^9 + 7.
#
# 2. Cartesian tree form
# Order the max-tree by prime-factor count and store the original
# number at each node. The number of intervals owned by a node tells
# us how many times we can use that number.
#
# 3. Query
#     6       In [8, 6], 6 wins two intervals and 8 wins one.
#    /        For k = 2, take the largest values available: 8 * 6.
#   8
def maximize_score(nums, k):
    scores = [0] * (max(nums) + 1)
    for p in range(2, len(scores)):
        if scores[p] == 0:
            for j in range(p, len(scores), p):
                scores[j] += 1
    t = cartesian_tree(nums, key=lambda i: (-scores[nums[i]], i))
    answer = 1
    for v in sorted(t.nodes, key=lambda v: -v.value):
        take = min(k, t.count_intervals_with_lca(v))
        answer = answer * pow(v.value, take, MOD) % MOD
        k -= take
        if not k:
            break
    return answer


# LC 1597. Build Binary Expression Tree From Infix Expression
#
# 1. Problem
# Build the expression tree for a valid infix expression with
# single-digit operands, binary +, -, *, /, and parentheses.
#
# 2. Cartesian tree form
# The operators are gaps between operands. The outermost operator
# with lowest precedence becomes the root. Take the rightmost on ties
# so operators of equal precedence associate to the left.
#
# 3. Query
#     -       In 8-3-1 the second minus is the root. Fill the empty
#    / \      child slots with the digits in order to get (8-3)-1.
#   -   1
#  / \
# 8   3
@dataclass
class Expr:
    value: str
    left: Expr | None = None
    right: Expr | None = None


def expression_tree(s):
    operators, keys, operands = [], [], []
    depth = 0
    for c in s:
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c in "+-*/":
            keys.append((depth, int(c in "*/"), -len(operators)))
            operators.append(c)
        elif c.isdigit():
            operands.append(Expr(c))
    t = cartesian_tree(operators, key=lambda i: keys[i], weight=lambda _: 0)
    return gap_tree(t, operands, lambda v, l, r: Expr(v.value, l, r))


# LC 1569. Number of Ways to Reorder Array to Get Same BST
#
# 1. Problem
# Count the other insertion orders that give the same binary search
# tree on distinct values. Return the count modulo 10^9 + 7.
#
# 2. Cartesian tree form
# A BST reads in sorted order. Each subtree’s root was inserted
# first, so use the insertion time as its min-tree key. The number
# of valid orders is n! divided by the product of all subtree sizes.
#
# 3. Query
#     2       For [2, 1, 3], there are 3! / (3 * 1 * 1) = 2 orders.
#    / \      Subtract the given order, leaving [2, 3, 1].
#   1   3
def num_of_ways(nums):
    a = sorted(nums)
    time = {x: i for i, x in enumerate(nums)}
    t = cartesian_tree(a, key=lambda i: time[a[i]])
    numerator = denominator = 1
    for i, v in enumerate(t.nodes, 1):
        numerator = numerator * i % MOD
        denominator = denominator * t.subtree_size(v) % MOD
    return (numerator * pow(denominator, -1, MOD) - 1) % MOD


# Trees on gaps
#
# 1. Problem
# Given the gaps between adjacent objects, build a hierarchy whose
# leaves are the objects. Try common-prefix lengths between sorted
# suffixes, or distances between sorted points on a line.
#
# 2. Cartesian tree form
# Each gap becomes an internal node. Split sorted suffixes at a
# smallest adjacent common-prefix length. Split a path or sorted
# points at a largest edge weight. Fill missing children with leaves
# in their original order. Equal gap values give binary refinements.
#
# 3. Query
#     3       Points [0, 1, 4] have gaps [1, 3]. Cut the merge at
#    / \      level 3 to find the groups at distance threshold 1.
#   1   4     They are [0, 1] and [4].
#  / \
# 0   1
@dataclass
class Merge:
    level: int
    left: object
    right: object


def gap_tree(t, leaves, combine):
    if len(leaves) != len(t.nodes) + 1:
        raise ValueError("one more leaf than gaps required")
    results = {}
    for v in t.postorder():
        left = results[v.left] if v.left else leaves[v.idx]
        right = results[v.right] if v.right else leaves[v.idx + 1]
        results[v] = combine(v, left, right)
    return results[t.root] if t.root else leaves[0]


def suffix_hierarchy(suffixes, lcp):
    t = cartesian_tree(lcp)
    return gap_tree(t, suffixes, lambda v, l, r: Merge(v.value, l, r))


def path_hierarchy(vertices, edges):
    t = cartesian_tree(edges, key=lambda i: (-edges[i], i))
    return gap_tree(t, vertices, lambda v, l, r: Merge(v.value, l, r))


def single_linkage(points):
    points = sorted(points)
    return path_hierarchy(points, [b - a for a, b in zip(points, points[1:])])


def threshold_components(root, threshold):
    # For max-gap hierarchies: include edges of weight <= threshold.
    groups, stack = [], [root]
    while stack:
        v = stack.pop()
        if isinstance(v, Merge) and v.level > threshold:
            stack.extend([v.right, v.left])
        else:
            group, pending = [], [v]
            while pending:
                u = pending.pop()
                if isinstance(u, Merge):
                    pending.extend([u.right, u.left])
                else:
                    group.append(u)
            groups.append(group)
    return groups


# Treaps
#
# 1. Problem
# Build a static binary tree on a sequence with randomly assigned
# priorities. Preserve the sequence in order.
#
# 2. Cartesian tree form
# Give each position a random priority as its min-tree key. The
# position with the smallest priority becomes the root. A seed lets
# us repeat the same draw of priorities.
#
# 3. Query
#     b       For values [a, b, c] and priorities [7, 2, 5], b has
#    / \      the smallest priority. Which two values are its children?
#   a   c
def random_priority_tree(a, seed=0):
    rng = Random(seed)
    priorities = [rng.random() for _ in a]
    return cartesian_tree(a, key=lambda i: (priorities[i], i), weight=lambda _: 0)


def regression_tests():
    assert minimum_cost_tree([6, 2, 4]) == 32
    assert total_strength([1, 3, 1, 2]) == 44
    assert beautiful_towers([5, 3, 4, 1, 1]) == 13
    assert painting_fence([2, 2, 1, 2, 1]) == 3
    assert visible_people([10, 6, 8, 5, 11, 9]) == [3, 1, 2, 1, 1, 0]
    assert boundary_maximum_subarrays([1, 4, 3, 3, 2]) == 6
    assert valid_subarray_size([1, 3, 4, 3, 1], 6) == 3
    assert histogram_statistics([[1, 0, 1], [1, 1, 0], [1, 1, 0]]) == (13, 4)
    assert maximize_score([8, 3, 9, 3, 8], 2) == 81
    assert num_of_ways([3, 4, 5, 1, 2]) == 5
    assert expression_tree("1*(2+3)-4/5") == Expr(
        "-",
        Expr("*", Expr("1"), Expr("+", Expr("2"), Expr("3"))),
        Expr("/", Expr("4"), Expr("5")),
    )
    assert threshold_components(single_linkage([0, 1, 4, 10, 12, 13]), 2.5) == [
        [0, 1],
        [4],
        [10, 12, 13],
    ]
    assert suffix_hierarchy(["a$", "ana$", "anana$"], [1, 3]) == Merge(
        1, "a$", Merge(3, "ana$", "anana$")
    )
    # Exhaustively compare interval identities with direct enumeration.
    for n in range(1, 7):
        for a in product(range(1, 4), repeat=n):
            intervals = [a[i:j] for i in range(n) for j in range(i + 1, n + 1)]
            assert total_strength(a) == sum(min(s) * sum(s) for s in intervals)
            assert boundary_maximum_subarrays(a) == sum(
                s[0] == s[-1] == max(s) for s in intervals
            )
            expected = [
                sum(min(a[min(i, j) : max(i, j) + 1]) for j in range(n))
                for i in range(n)
            ]
            assert bottleneck_sums(a) == expected
            assert beautiful_towers(a) == max(expected)
            # Independent interval-DP oracle for the full binary tree cost.
            dp = {}
            for length in range(1, n + 1):
                for i in range(n - length + 1):
                    j = i + length
                    dp[i, j] = min(
                        (
                            dp[i, k] + dp[k, j] + max(a[i:k]) * max(a[k:j])
                            for k in range(i + 1, j)
                        ),
                        default=0,
                    )
            assert minimum_cost_tree(a) == dp[0, n]
    assert beautiful_towers(list(range(1, 5001))) == 5000 * 5001 // 2


if __name__ == "__main__":
    regression_tests()

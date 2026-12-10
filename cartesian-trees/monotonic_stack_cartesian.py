"""Monotonic-stack exercises as queries on a Cartesian tree.

Read the solutions first. The shared tree implementation follows them.
Inorder traversal recovers the input. The smallest key wins each subtree.
Run this file to check the worked examples.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from random import Random

MOD = 1_000_000_007


# The subtree rooted at a[k] represents all subarrays whose minimum occurs
# at k (taking the leftmost minimum on ties). Read the subtree in array
# order: every contiguous run through k is one of those subarrays, and
# the whole subtree is the widest one.

# LC 84. Largest Rectangle in Histogram
#
# 1. Problem
# Given unit-width histogram bars, find the largest rectangle that fits
# under a contiguous run of bars.
#
# 2. Cartesian tree form
# Each node is a bar, and its value is the bar's height. Its subtree
# represents the runs of bars with that bar as their minimum. The whole
# subtree is the widest such run: one unit of width per node.
#
# 3. Query
#       4       Bars [8, 4, 6]: height 4, width 3.
#      / \
#     8   6
#
# Maximize node height × subtree size.
def largest_rectangle(heights):
    t = cartesian_tree(heights, key=lambda i: (heights[i], i))
    return max((v.value * t.subtree_size(v) for v in t.nodes), default=0)


# LC 1793. Maximum Score of a Good Subarray
#
# 1. Problem
# Given positive values and an index k, maximize minimum × length over
# contiguous subarrays containing k.
#
# 2. Cartesian tree form
# Each node is an array element. Its subtree is the widest subarray with
# that element as its minimum. The ancestors of the element at k, including
# the element itself, are exactly the roots of subtrees that contain k.
#
# 3. Query
#       4       With k at 6, the subtree at 4 contains k;
#      / \      the subtree at 8 does not.
#     8  [6]
#
# Maximize node value × subtree size along the path from k to the root.
def maximum_good_score(nums, k):
    t = cartesian_tree(nums, key=lambda i: (nums[i], i))
    return max(v.value * t.subtree_size(v)
               for v in t.ancestors_including_self(t.nodes[k]))


# LC 907. Sum of Subarray Minimums
#
# 1. Problem
# Sum the minima of all nonempty contiguous subarrays, modulo 10^9 + 7.
#
# 2. Cartesian tree form
# Each node is an array element. Its subtree represents all subarrays with
# that element as their minimum. The start can be any node in the left
# subtree or the root itself; the end can be the root or any node in the
# right subtree. The root is the endpoints' lowest common ancestor.
#
# 3. Query
#       4       Starts: 8 or 4. Ends: 4 or 6.
#      / \      This 4 is the minimum of 2 × 2 subarrays.
#     8   6
#
# Sum node value × number of endpoint pairs with that node as their LCA.
def sum_subarray_mins(a):
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    total = 0
    for v in t.nodes:
        total = (total + v.value * t.count_intervals_with_lca(v)) % MOD
    return total


# LC 1856. Maximum Subarray Min-Product
#
# 1. Problem
# For a positive array, maximize minimum × sum over nonempty contiguous
# subarrays. Return the winning product modulo 10^9 + 7.
#
# 2. Cartesian tree form
# Each node is an array element. Its value is the minimum of its subtree,
# and the subtree sum is the sum of the widest subarray with that minimum.
# All entries are positive, so that subarray also has the largest sum for
# that minimum.
#
# 3. Query
#       4       Subarray [8, 4, 6]: minimum 4, sum 18.
#      / \
#     8   6
#
# Maximize node value × subtree sum, then reduce modulo 10^9 + 7.
def maximum_min_product(nums):
    t = cartesian_tree(nums, key=lambda i: (nums[i], i))
    return max(v.value * t.subtree_sum(v) for v in t.nodes) % MOD


# LC 1526. Minimum Number of Increments on Subarrays
#
# 1. Problem
# Starting from zeros, one operation adds one to any contiguous interval.
# Find the fewest operations that produce the target heights.
#
# 2. Cartesian tree form
# Each node is a target bar. Its subtree is a contiguous run of bars that
# must all reach the root's height. A parent-child edge is the extra height
# shared by every bar in the child's run. Above the child's height, the
# runs on its left and right need separate increments.
#
# 3. Query
#        2
#       /       The edge from 2 to 4 adds two layers across [8, 4, 6].
#      4
#     / \
#    8   6
#
# Sum child height minus parent height over the edges, plus the root height.
def minimum_increments(target):
    t = cartesian_tree(target, key=lambda i: (target[i], i))
    return sum(v.value - (v.parent.value if v.parent else 0) for v in t.nodes)


# Nearest smaller on each side
#
# 1. Problem
# For each position, return the closest strictly smaller index to its
# left and to its right. Use None when a side has no such index.
#
# 2. Cartesian tree form
# Each node is an array position. The positions immediately outside its
# min-subtree are its first ancestors to the left and right in array order.
# Every intervening value is at least the node's value.
#
# 3. Query
#      1
#       \       Around the subtree at 4:  1 | 8  4  6 | 2
#        2      The smaller neighbors are 1 and 2.
#       /
#      4
#     / \
#    8   6
#
# Return those ancestors' indices. To skip equals, favor later indices
# for the left query and earlier indices for the right query.
def nearest_smaller(a):
    left = cartesian_tree(a, key=lambda i: (a[i], -i))
    right = cartesian_tree(a, key=lambda i: (a[i], i))
    result = []
    for u, v in zip(left.nodes, right.nodes):
        before = left.first_ancestor_to_left(u)
        after = right.first_ancestor_to_right(v)
        result.append((before.idx if before else None, after.idx if after else None))
    return result


# Queries on a max-tree.

# LC 496. Next Greater Element
#
# 1. Problem
# For each queried value in a distinct-valued array, return the first
# larger value to its right, or -1 if none exists.
#
# 2. Cartesian tree form
# Each node is an element of the distinct-valued array. Its right subtree
# is the run of smaller elements immediately after it. The first ancestor
# to its right is the larger element immediately after that run.
#
# 3. Query
#        4       Inorder: [1, 3, 4, 2]
#       / \      For 1 the right ancestor is 3. For 2 there is none.
#      3   2
#     /
#    1
#
# Return the right ancestor's value, or -1 if absent.
def next_greater_element(nums1, nums2):
    t = cartesian_tree(nums2, key=lambda i: (-nums2[i], i))
    answers = {}
    for v in t.nodes:
        warmer = t.first_ancestor_to_right(v)
        answers[v.value] = warmer.value if warmer else -1
    return [answers[x] for x in nums1]


# LC 739. Daily Temperatures
#
# 1. Problem
# For each day, return the wait in days until a strictly warmer reading.
# Return zero if no warmer day follows.
#
# 2. Cartesian tree form
# Each node is a day, its value is the temperature, and inorder is calendar
# order. Its right subtree is the run of cooler or equally warm days that
# follows it. The first ancestor to its right is the first warmer day.
# Earlier days win ties so an equal reading stays in that run.
#
# 3. Query
#        75 (day 2)
#       /
#     70 (day 0)       Both 70s have the same warmer day.
#       \
#       70 (day 1)
#
# Subtract the day's index from its right ancestor's index, or return zero
# if absent. The waits for days 0 and 1 are 2 and 1.
def daily_temperatures(temperatures):
    t = cartesian_tree(temperatures, key=lambda i: (-temperatures[i], i))
    waits = []
    for v in t.nodes:
        warmer = t.first_ancestor_to_right(v)
        waits.append(warmer.idx - v.idx if warmer else 0)
    return waits


# LC 901. Online Stock Span
#
# 1. Problem
# As each price arrives, count the consecutive days ending today whose
# prices are at most today's price.
#
# 2. Cartesian tree form
# Each node is a trading day, and its value is the price. Today's left
# subtree is the consecutive run of preceding days priced at or below
# today. Later days win ties so earlier equal prices belong to that run.
#
# 3. Query
#      100
#         \        For prices [100, 80, 80, 90], both 80s are in
#         90       today's left subtree. The 100 is outside it.
#        /
#       80
#      /
#     80
#
# Return one for today plus the size of its left subtree at insertion.
class StockSpanner:

    def __init__(self):
        self.tree = CartesianTree()

    def next(self, price):
        idx = len(self.tree.nodes)
        today = self.tree.append(price, (-price, -idx))
        return 1 + self.tree.subtree_size(today.left)


# LC 42. Trapping Rain Water
#
# 1. Problem
# Given unit-width bars, find the total volume of rainwater trapped
# between them.
#
# 2. Cartesian tree form
# Each node is a bar. Its max-subtree is a contiguous strip of terrain
# whose highest bar is the root. Its first ancestors to the left and right
# are the enclosing walls. Above the root, water spans the whole strip up
# to the lower wall. The children account for water below that height.
#
# 3. Query
#     3
#      \           Heights [3, 0, 1, 0, 2]. Each 0 holds one unit
#       2          up to height 1. The subtree [0, 1, 0] holds three
#      /           more units between heights 1 and 2.
#     1
#    / \
#   0   0
#
# Sum subtree size × (lower wall height − root height) over subtrees
# with walls on both sides.
def trapped_water(heights):
    t = cartesian_tree(heights, key=lambda i: (-heights[i], i))
    water = 0
    for v in t.nodes:
        left = t.first_ancestor_to_left(v)
        right = t.first_ancestor_to_right(v)
        if left and right:
            depth = min(left.value, right.value) - v.value
            water += depth * t.subtree_size(v)
    return water


# Further Cartesian tree exercises.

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


# Tree vocabulary and construction.

@dataclass(eq=False)
class Node:
    idx: int
    value: object
    key: object
    idx_lo: int
    tree: CartesianTree
    left: Node | None = None
    right: Node | None = None
    parent: Node | None = None
    _stop: int | None = None

    @property
    def idx_hi(self):
        # Every node still on the right spine extends to the current end.
        return len(self.tree.nodes) if self._stop is None else self._stop


class CartesianTree:
    def __init__(self, *, weight=lambda x: x):
        self._weight = weight
        self.nodes = []
        self.root = None
        self._spine = []
        self._prefix_sums = [0]
        self._prefix_of_prefix = [0, 0]

    def append(self, value, key):
        prefix_sum = self._prefix_sums[-1] + self._weight(value)
        idx = len(self.nodes)
        left = None
        while self._spine and key < self._spine[-1].key:
            left = self._spine.pop()
            left._stop = idx

        node = Node(idx, value, key, left.idx_lo if left else idx, self, left)
        if left:
            left.parent = node
        if self._spine:
            node.parent = self._spine[-1]
            node.parent.right = node
        else:
            self.root = node
        self.nodes.append(node)
        self._spine.append(node)
        self._prefix_sums.append(prefix_sum)
        self._prefix_of_prefix.append(self._prefix_of_prefix[-1] + self._prefix_sums[-1])
        return node

    def subtree_range(self, v):
        return range(v.idx_lo, v.idx_hi) if v else range(0)

    def subtree_size(self, v):
        return len(self.subtree_range(v))

    def subtree_sum(self, v):
        return self._prefix_sums[v.idx_hi] - self._prefix_sums[v.idx_lo] if v else 0

    def ancestors_including_self(self, v):
        while v:
            yield v
            v = v.parent

    def first_ancestor_to_left(self, v):
        return self.nodes[v.idx_lo - 1] if v.idx_lo else None

    def first_ancestor_to_right(self, v):
        return self.nodes[v.idx_hi] if v.idx_hi < len(self.nodes) else None

    def lca(self, u, v):
        lo, hi = sorted((u.idx, v.idx))
        node = self.root
        while node.idx < lo or node.idx > hi:
            node = node.right if node.idx < lo else node.left
        return node

    def count_intervals_with_lca(self, v):
        if v is None:
            return 0
        return (1 + self.subtree_size(v.left)) * (1 + self.subtree_size(v.right))


    def edges(self):
        return ((v.parent, v) for v in self.nodes if v.parent is not None)

    def preorder(self):
        stack = [self.root] if self.root else []
        while stack:
            v = stack.pop()
            yield v
            if v.right:
                stack.append(v.right)
            if v.left:
                stack.append(v.left)

    def postorder(self):
        stack = [(self.root, False)] if self.root else []
        while stack:
            node, visited = stack.pop()
            if visited:
                yield node
                continue
            stack.append((node, True))
            if node.right:
                stack.append((node.right, False))
            if node.left:
                stack.append((node.left, False))

    def fold_subtrees(self, algebra, empty):
        results = {}
        for v in self.postorder():
            results[v] = algebra(v, results.get(v.left, empty),
                                 results.get(v.right, empty))
        return results

    def left_spine(self, v):
        while v:
            yield v
            v = v.left

    def equal_value_component_sizes(self):
        # The caller must use a key monotone in value for the interval theorem.
        owner, sizes = {}, {}
        for v in self.preorder():
            p = v.parent
            r = owner[p] if p and p.value == v.value else v
            owner[v] = r
            sizes[r] = sizes.get(r, 0) + 1
        return sizes.values()

    def sum_interval_sums_with_lca(self, v):
        if v is None:
            return 0
        # P[j] = sum of weights before j. Q[j] = sum(P[:j]).
        # Each interval [i,j) has i in [lo,k], j in [k+1,hi].
        lo, k, hi = v.idx_lo, v.idx, v.idx_hi
        q = self._prefix_of_prefix
        return ((k-lo+1) * (q[hi+1]-q[k+1])
                - (hi-k) * (q[k+1]-q[lo]))

    def lca_sums(self, weight=lambda v: v.value, mass=lambda v: 1):
        masses = self.fold_subtrees(lambda v,l,r: mass(v)+l+r, 0)
        result = {}
        for v in self.preorder():
            p = v.parent
            result[v] = (result[p] if p else 0) + masses[v] * (
                weight(v) - (weight(p) if p else 0))
        return [result[v] for v in self.nodes]


def cartesian_tree(a, *, key=None, weight=lambda x: x):
    if key is None:
        key = lambda i: a[i]
    tree = CartesianTree(weight=weight)
    for i, value in enumerate(a):
        tree.append(value, key(i))
    return tree


def regression_tests():
    a = [3, 7, 1, 8, 4, 6, 2]
    t = cartesian_tree(a, key=lambda i: (a[i], i))
    fork = t.nodes[4]
    assert t.lca(fork.left, fork.right) is fork
    assert list(t.subtree_range(fork)) == [3, 4, 5]
    assert largest_rectangle(a) == maximum_good_score(a, 5) == 12
    assert sum_subarray_mins(a) == 66
    assert maximum_min_product(a) == 72
    assert minimum_increments(a) == 16
    assert nearest_smaller([2, 2, 1]) == [(None, 2), (None, 2), (None, None)]

    assert next_greater_element([4, 1, 2], [1, 3, 4, 2]) == [-1, 3, -1]
    a = [70, 70, 75, 72]
    assert daily_temperatures(a) == [2, 1, 0, 0]
    stock = StockSpanner()
    assert [stock.next(p) for p in [100, 80, 80, 90]] == [1, 1, 2, 3]
    a = [3, 0, 1, 0, 2]
    assert trapped_water(a) == 5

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

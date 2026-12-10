"""Monotonic-stack exercises as queries on a Cartesian tree.

Read the solutions first. The shared tree implementation follows them.
Inorder traversal recovers the input. The smallest key wins each subtree.
Run this file to check the worked examples.
"""

from __future__ import annotations

from dataclasses import dataclass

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


if __name__ == "__main__":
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

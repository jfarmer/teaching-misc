"""1. Where do we get the tree?

Imagine an oracle hands you a bag containing every answer exactly once.
How would you sort them? Pick a bucket. What problem is left inside it?

Start with abc. Assume distinct symbols throughout the string examples.
Before reading on, try "starts with", "contains a" and "length" on both
permutations and subsequences. Include the empty subsequence.
"""

from itertools import combinations, permutations
from math import comb


# 1A. Ask the same question of two different objects.
#
# All six permutations contain a. That bucket is the original problem!
# But in the bucket starting with b, stripping b leaves ac and ca.
# Putting b back is the inverse. We have just designed a generator.

def starts_with(xs):
    if not xs:
        yield ""
        return
    for i, x in enumerate(xs):
        for tail in starts_with(xs[:i] + xs[i + 1:]):
            yield x + tail


# Turn the question around. Instead of fixing a position and varying its
# occupant, fix an occupant and vary its position. Remove a from each
# answer. Every bucket now contains exactly the permutations of bc.
# We can traverse those smaller answers once and interleave the buckets.

def by_position(xs):
    if not xs:
        yield ""
        return
    for p in by_position(xs[1:]):
        for i in range(len(p) + 1):
            yield p[:i] + xs[0] + p[i:]


# 1B. Contains a? For subsequences this time the question has two answers.
# The buckets are {a, ab, ac, abc} and {"", b, c, bc}. Stripping a when
# present leaves the same residual problem on both sides.

def by_membership(xs):
    if not xs:
        yield ""
        return
    for tail in by_membership(xs[1:]):
        yield xs[0] + tail
        yield tail


# What starts with b? Only b and bc. Choosing b rules out everything
# earlier than b. Every call has one answer that chooses nothing further.

def by_first(xs):
    yield ""
    for i, x in enumerate(xs):
        for tail in by_first(xs[i + 1:]):
            yield x + tail


# 1C. Length gives buckets of sizes 1, 3, 3, 1. Can a three-element
# bucket be a copy of an unrestricted subsequence problem? Its cardinality
# would have to be a power of two. Add a parameter and try again.
#
# Exercise. Derive both functions below before reading them. What does
# the upper bound on the first chosen index guarantee?

def choose_by_membership(xs, k):
    if k == 0:
        yield ""
    elif 0 < k <= len(xs):
        for tail in choose_by_membership(xs[1:], k - 1):
            yield xs[0] + tail
        yield from choose_by_membership(xs[1:], k)


def choose_by_first(xs, k):
    if k == 0:
        yield ""
    elif k > 0:
        for i in range(len(xs) - k + 1):
            for tail in choose_by_first(xs[i + 1:], k - 1):
                yield xs[i] + tail


# 1D. Consecutive Numbers Sum (LC 829). Use positive integers, including
# singletons. Write all answers for 15 on the board. Reveal only a length.
#
# k consecutive terms starting at a sum to k*a + k*(k-1)/2.
# Thus k determines at most one candidate. The smallest possible sum at
# length k is k*(k+1)/2. After that exceeds n, no longer length can work.
# Each range is a compact answer. Counting takes O(sqrt(n)) arithmetic
# operations and O(1) auxiliary words. Printing the terms costs extra.

def consecutive_sums(n):
    k = 1
    while k * (k + 1) // 2 <= n:
        start, remainder = divmod(n - k * (k - 1) // 2, k)
        if remainder == 0:
            yield range(start, start + k)
        k += 1


# 1E. Transfer. For steps of size 1 or 2, how many ways reach n?
# Group by first step. Alternatively group by the position of the first
# 2 (including the exceptional all-ones answer), or by the number of 2s.
# With j twos there are n-j slots. Equivalently length k forces j=n-k.

def stairs(n):
    ways = [1]  # one empty climb
    for height in range(1, n + 1):
        ways.append(ways[-1] + (ways[-2] if height >= 2 else 0))
    return ways


def stairs_by_twos(n):
    return sum(comb(n - j, j) for j in range(n // 2 + 1))


# 1F. Combination Sum. Positive, distinct candidates in increasing order,
# reusable without limit. Each answer is written in nondecreasing order.
# Exercise. Which recursive calls keep the current candidate, and why?

def coin_sums(xs, target, question):
    if target == 0:
        yield ()
        return
    if not xs or target < xs[0]:
        return

    x = xs[0]
    if question == "contains":
        yield from coin_sums(xs[1:], target, question)
        for tail in coin_sums(xs, target - x, question):
            yield (x,) + tail
    elif question == "first":
        for i, y in enumerate(xs):
            if y > target:
                break
            for tail in coin_sums(xs[i:], target - y, question):
                yield (y,) + tail
    elif question == "multiplicity":
        for k in range(target // x + 1):
            for tail in coin_sums(xs[1:], target - k * x, question):
                yield (x,) * k + tail
    else:
        raise ValueError(question)


if __name__ == "__main__":
    for n in range(7):
        s = "abcdef"[:n]
        expected = ["".join(p) for p in permutations(s)]
        assert sorted(starts_with(s)) == sorted(by_position(s)) == expected
        all_subs = []
        for k in range(n + 1):
            group = ["".join(p) for p in combinations(s, k)]
            assert list(choose_by_first(s, k)) == list(choose_by_membership(s, k)) == group
            all_subs.extend(group)
        assert sorted(by_membership(s)) == sorted(by_first(s)) == sorted(all_subs)

    print("Membership order", list(by_membership("abc")))
    print("First-element order", list(by_first("abc")))
    answers = [tuple(r) for r in consecutive_sums(15)]
    assert answers == [(15,), (7, 8), (4, 5, 6), (1, 2, 3, 4, 5)]
    print("Consecutive sums of 15", answers)
    for n in range(20):
        w = stairs(n)
        assert w[n] == stairs_by_twos(n) == 1 + sum(w[:-2])
    for question in ("contains", "first", "multiplicity"):
        assert sorted(coin_sums((2, 3, 5), 10, question)) == [
            (2, 2, 2, 2, 2), (2, 2, 3, 3), (2, 3, 5), (5, 5)
        ]

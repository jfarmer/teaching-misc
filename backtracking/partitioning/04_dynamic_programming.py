"""4. What question are we asking about the paths?

Use vertices 0 through n, with every edge going forward. The numbering
already supplies a topological order. If a graph came without one, Kahn's
algorithm would supply it. Each neighbor yields a label and a destination.
"""

from functools import cache
from math import inf


# 4A. Each prefix reaching u extends once along each edge out of u.
# Duplicate destinations can be intentional. Count the edges separately.

def count_paths(n, neighbors):
    count = [0] * (n + 1)
    count[0] = 1
    for u in range(n):
        for _, v in neighbors(u):
            count[v] += count[u]
    return count[n]


# Turn around. The empty suffix at the destination has one realization.
# The cache key is exactly the vertex. Recursion depth can reach n.

def count_suffixes(n, neighbors):
    @cache
    def visit(u):
        if u == n:
            return 1
        return sum(visit(v) for _, v in neighbors(u))
    return visit(0)


def reachable(n, neighbors):
    seen = {0}
    for u in range(n):
        if u in seen:
            seen.update(v for _, v in neighbors(u))
    return n in seen


# 4B. A Boolean summary of suffixes can speed up enumeration itself.
# Reverse order ensures every successor has already been classified.
# Storing only live edges avoids rescanning dead branches on every visit.

def prune(n, neighbors):
    live = [[] for _ in range(n + 1)]
    for u in reversed(range(n)):
        live[u] = [(x, v) for x, v in neighbors(u) if v == n or live[v]]
    return live


def paths(n, neighbors):
    path = []

    def visit(u):
        if u == n:
            yield tuple(path)
            return
        for label, v in neighbors(u):
            path.append(label)
            yield from visit(v)
            path.pop()

    yield from visit(0)


# 4C. Only the update rule and the identity for unreachable states change.
# Negative weights pose no difficulty in a DAG.

def shortest_path(n, neighbors, cost=lambda label: 1):
    dist = [inf] * (n + 1)
    dist[0] = 0
    for u in range(n):
        for label, v in neighbors(u):
            dist[v] = min(dist[v], dist[u] + cost(label))
    return dist[n]


def longest_path(n, neighbors, reward):
    best = [-inf] * (n + 1)
    best[0] = 0
    for u in range(n):
        for label, v in neighbors(u):
            best[v] = max(best[v], best[u] + reward(label))
    return best[n]


# 4D. Word Break I and II. With a trie we could walk characters from i until a
# missing branch. Here we use bounded slices instead.
# With max word length L, slicing and hashing cost O(n L^2) in the worst
# case. Storing words as edge labels also stores their characters.

def dictionary_edges(s, words):
    width = max(map(len, words), default=0)

    def neighbors(i):
        for j in range(i + 1, min(i + width, len(s)) + 1):
            word = s[i:j]
            if word in words:
                yield word, j
    return neighbors


def sentences(s, words):
    n = len(s)
    graph = prune(n, dictionary_edges(s, words))
    for parts in paths(n, graph.__getitem__):
        yield " ".join(parts)


# Extra Characters. A free dictionary edge consumes an entire word.
# A skip edge costs one. Use a distinct label even for single-letter words.

def extra_characters(s, words):
    take = dictionary_edges(s, words)

    def neighbors(i):
        yield 1, i + 1
        for _, j in take(i):
            yield 0, j

    return shortest_path(len(s), neighbors, cost=lambda x: x)


# 4E. Palindrome Partitioning I and II. Generate just the legal edges.
# Each palindrome has a unique center. Each successful expansion emits
# one edge with a constant-size interval label. Total cost O(n + E).

def palindrome_graph(s):
    graph = [[] for _ in range(len(s) + 1)]
    for center in range(len(s)):
        for right in (center, center + 1):
            i, j = center, right
            while i >= 0 and j < len(s) and s[i] == s[j]:
                graph[i].append(((i, j + 1), j + 1))
                i -= 1
                j += 1
    return graph


def partitions(s):
    graph = palindrome_graph(s)
    for path in paths(len(s), graph.__getitem__):
        yield tuple(s[i:j] for i, j in path)


def min_cuts(s):
    graph = palindrome_graph(s)
    return max(0, shortest_path(len(s), graph.__getitem__) - 1)


# 4F. Return to membership. Taking a house rules out its successor.
# At the last house, two edges to the same sink encode different rewards.

def rob(houses):
    n = len(houses)

    def neighbors(i):
        yield 0, i + 1
        yield houses[i], min(i + 2, n)

    return longest_path(n, neighbors, reward=lambda x: x)


# 4G. Decode Ways. The digit string has one edge per valid one- or
# two-digit code. Exercise. Inline neighbors into count_paths, then
# ask how long a vertex's contribution must stay in memory.

def codes(s):
    def neighbors(i):
        if i < len(s) and s[i] != "0":
            yield s[i], i + 1
            if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
                yield s[i:i + 2], i + 2
    return neighbors


def decode_inlined(s):
    n = len(s)
    count = [1] + [0] * n
    for i, digit in enumerate(s):
        if digit != "0":
            count[i + 1] += count[i]
            if i + 1 < n and int(s[i:i + 2]) <= 26:
                count[i + 2] += count[i]
    return count[n]


def decode_rolling(s):
    # At i, current is final. pending holds contributions to i+1
    # already sent by earlier vertices. No edge jumps farther than two.
    current, pending = 1, 0
    for i, digit in enumerate(s):
        jump = 0
        if digit != "0":
            pending += current
            if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
                jump = current
        current, pending = pending, jump
    return current


if __name__ == "__main__":
    words = {"cats", "cat", "and", "sand", "dog"}
    for s in ("catsanddog", "catsandog", ""):
        edges = dictionary_edges(s, words)
        outputs = list(sentences(s, words))
        assert reachable(len(s), edges) == bool(outputs)
        assert count_paths(len(s), edges) == count_suffixes(len(s), edges) == len(outputs)
        print(repr(s), outputs)
    assert list(sentences("catsanddog", words)) == ["cat sand dog", "cats and dog"]
    assert not list(sentences("a" * 50 + "b", {"a", "aa", "aaa"}))
    assert extra_characters("leetscode", {"leet", "code", "leetcode"}) == 1
    assert len(list(partitions("aabaa"))) == 6
    assert min_cuts("aabac") == 2 and min_cuts("") == 0
    assert rob([2, 7, 9, 3, 1]) == 12 and rob([]) == 0
    for s, expected in [("", 1), ("0", 0), ("06", 0), ("101", 1),
                        ("27", 1), ("226", 3), ("12121", 8), ("100", 0)]:
        assert count_paths(len(s), codes(s)) == count_suffixes(len(s), codes(s)) == expected
        assert decode_inlined(s) == decode_rolling(s) == expected
    print("12121 has", decode_rolling("12121"), "decodings")

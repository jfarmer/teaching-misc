"""2. Give me a tree and I already know how to traverse it.

A node is (history, state). Use tuples for histories so siblings cannot
mutate one another. An admissible node is worth exploring. A solution is
a node worth reporting. Can a solution have children? Can a leaf fail?
"""

from collections import deque


def dfs(root, children, admissible):
    if admissible(root):
        yield root
        for child in children(root):
            yield from dfs(child, children, admissible)


def bfs(root, children, admissible):
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if admissible(node):
            yield node
            queue.extend(children(node))


def accept_all(node):
    return True


def exhausted(node):
    return not node[1]


def answers(xs, children, admissible=accept_all, solution=exhausted, walk=dfs):
    for node in walk(((), xs), children, admissible):
        if solution(node):
            yield node[0]


# 2A. These six functions define trees. None calls itself.
# For membership and first element, use input order to canonicalize sets.
# Without that convention we might construct {a,b} as both ab and ba.

def by_membership(node):
    path, xs = node
    if xs:
        yield path + (xs[0],), xs[1:]
        yield path, xs[1:]


def by_first(node):
    path, xs = node
    for i, x in enumerate(xs):
        yield path + (x,), xs[i + 1:]


def by_first_unused(node):
    path, xs = node
    for i, x in enumerate(xs):
        yield path + (x,), xs[:i] + xs[i + 1:]


def by_first_boundary(node):
    path, xs = node
    for i in range(1, len(xs) + 1):
        yield path + (xs[:i],), xs[i:]


def by_multiplicity(node):
    path, counts = node
    if counts:
        x, bound = counts[0]
        for k in range(bound + 1):
            yield path + (x,) * k, counts[1:]


def by_partner(node):
    path, xs = node
    for i in range(1, len(xs)):
        yield path + ((xs[0], xs[i]),), xs[1:i] + xs[i + 1:]


# 2B. Same tree, three constraints. Each earlier part passed its check
# when DFS visited the parent. Only the new part requires inspection.
# Exercise. Predict which of the eight segmentations of "abba" survive.

def palindromes(node):
    parts, _ = node
    return not parts or parts[-1] == parts[-1][::-1]


def in_dictionary(words):
    def legal(node):
        parts, _ = node
        return not parts or parts[-1] in words
    return legal


def ipv4(node):
    parts, rest = node
    slots = 4 - len(parts)
    if not slots <= len(rest) <= 3 * slots:
        return False
    if not parts:
        return True
    x = parts[-1]  # input consists of ASCII digits
    return len(x) <= 3 and (x == "0" or x[0] != "0") and int(x) <= 255


# 2C. Read a permutation of columns as one queen per row. Columns
# cannot repeat by construction. Only the new diagonals can conflict.

def queens(node):
    cols, _ = node
    if not cols:
        return True
    row = len(cols) - 1
    return all(row - r != abs(cols[-1] - c) for r, c in enumerate(cols[:-1]))


# Read a permutation of vertices as a schedule. Every prerequisite of
# the most recently scheduled job must already appear in its prefix.

def ready(prerequisites):
    def legal(node):
        order, _ = node
        return not order or prerequisites[order[-1]].issubset(order[:-1])
    return legal


# 2D. Fix the first unmatched vertex. Every matching specifies just one
# partner for it. Choosing an arbitrary edge instead could generate the
# same matching in several orders. Dominoes are edges of the grid graph.

def matchings(vertices, adjacent):
    def legal(node):
        pairs, _ = node
        return not pairs or adjacent(*pairs[-1])
    return answers(vertices, by_partner, legal)


def touches(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


# 2E. Avoid copying every prefix and suffix. Keep the path in the
# traversal and use indices for boundaries. Snapshot only at emission.
# Exercise. Why would yielding path itself give surprising results?
# The finally clause also restores the path if the generator closes early.

def split(s, legal):
    path = []

    def visit(i):
        if i == len(s):
            yield tuple(path)
            return
        for j in range(i + 1, len(s) + 1):
            if legal(i, j):
                path.append(s[i:j])
                try:
                    yield from visit(j)
                finally:
                    path.pop()

    yield from visit(0)


if __name__ == "__main__":
    leaves = list(answers("abc", by_membership))
    nodes = list(answers("abc", by_first, solution=accept_all, walk=bfs))
    assert sorted(nodes) == sorted(leaves) and len(nodes) == 8
    print("BFS by first element", ["".join(x) for x in nodes])
    assert len(list(answers(((1, 2), (2, 1)), by_multiplicity))) == 6

    s = "abba"
    pal = list(answers(s, by_first_boundary, palindromes))
    assert pal == list(split(s, lambda i, j: s[i:j] == s[i:j][::-1]))
    assert pal == [("a", "b", "b", "a"), ("a", "bb", "a"), ("abba",)]
    words = {"cats", "cat", "and", "sand", "dog"}
    sentences = answers("catsanddog", by_first_boundary, in_dictionary(words))
    assert [" ".join(p) for p in sentences] == ["cat sand dog", "cats and dog"]
    ips = answers("25525511135", by_first_boundary, ipv4)
    assert [".".join(p) for p in ips] == ["255.255.11.135", "255.255.111.35"]
    assert list(answers("0000", by_first_boundary, ipv4)) == [("0",) * 4]

    assert len(list(answers("abc", by_first_unused))) == 6
    boards = list(answers(tuple(range(4)), by_first_unused, queens))
    assert boards == [(1, 3, 0, 2), (2, 0, 3, 1)]
    jobs = {"a": set(), "b": set(), "c": {"a", "b"}}
    assert list(answers("abc", by_first_unused, ready(jobs))) == [
        ("a", "b", "c"), ("b", "a", "c")
    ]
    grid = [(r, c) for r in range(2) for c in range(3)]
    assert len(list(matchings(grid, lambda a, b: True))) == 15
    tilings = list(matchings(grid, touches))
    assert len(tilings) == 3 and not list(matchings(grid[:-1], touches))
    print("Perfect matchings on six vertices: 15. Domino tilings:", len(tilings))

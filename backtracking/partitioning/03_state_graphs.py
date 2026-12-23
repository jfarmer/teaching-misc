"""3. What can we forget?

Histories ab and ba pick out disjoint buckets of permutations. After
either one, the legal suffixes are identical. Keep the history on the
traversal stack and let the vertex describe just those suffixes.

Convention: neighbors(u) yields (label, destination) once per outgoing
edge. All accepting states here are sinks. The examples are finite DAGs.
"""

from itertools import permutations


def paths(source, neighbors, terminal):
    history = []

    def visit(u):
        if terminal(u):
            yield tuple(history)
            return
        for label, v in neighbors(u):
            history.append(label)
            try:
                yield from visit(v)
            finally:
                history.pop()

    yield from visit(source)


# 3A. Graph to tree. A separate occurrence for every path to a state.
# Equal labels on distinct edges can give equal tuples. Keep edge IDs
# if identity matters. This DFS visits every occurrence, even equal ones.

def unfold(neighbors):
    def children(node):
        history, state = node
        for label, v in neighbors(state):
            yield history + (label,), v
    return children


def dfs(node, children):
    yield node
    for child in children(node):
        yield from dfs(child, children)


def unused(remaining):
    for x in sorted(remaining):
        yield x, remaining - {x}


# Tree to graph. Project (history, remaining) onto remaining. The little
# experiment below checks the proposed quotient on a finite unfolding.
# Compare transitions once per node, including multiplicity. Concatenating
# all representatives' outgoing edges would overcount. Counter compares multisets.

def check_projection(nodes, children, accepting, project):
    from collections import Counter

    signatures = {}
    for node in nodes:
        edges = Counter((child[0][-1], project(child)) for child in children(node))
        signature = accepting(node), edges
        if signatures.setdefault(project(node), signature) != signature:
            return False
    return True


# 3B. Counterexample. Permute "abe" with no adjacent vowels. After ab
# we can choose e. After ba we cannot. Both have remaining set {e}.
# Exercise. What is the smallest question about the prefix that repairs it?

def vowel_children(node):
    history, remaining = node
    for x, rest in unused(remaining):
        if history and history[-1] in "aeiou" and x in "aeiou":
            continue
        yield history + (x,), rest


def remember_vowel(node):
    h, rest = node
    return rest, bool(h and h[-1] in "aeiou")


def safe_choices(state):
    rest, previous_vowel = state
    for x, smaller in unused(rest):
        now_vowel = x in "aeiou"
        if not (previous_vowel and now_vowel):
            yield x, (smaller, now_vowel)


# 3C. A very small multigraph. Keep both edges to i+1. Even with two
# different labels, a visited set keyed by vertex discards solutions.
# On "aa", two distinct paths emit "a". Decide whether the problem
# distinguishes index sets or strings before you count paths.

def membership(s):
    def neighbors(i):
        if i < len(s):
            yield s[i], i + 1
            yield "", i + 1
    return neighbors


# 3D. Two lattice graphs. Take or skip index i. Then try parentheses,
# where the invariant is 0 <= closed <= opened <= n.

def choose(n):
    def neighbors(state):
        i, k = state
        if 0 < k <= n - i:
            yield i, (i + 1, k - 1)
            if k < n - i:
                yield None, (i + 1, k)
    return neighbors


def parentheses(n):
    def neighbors(state):
        opened, closed = state
        if opened < n:
            yield "(", (opened + 1, closed)
        if closed < opened:
            yield ")", (opened, closed + 1)
    return neighbors


# 3E. The state of a segmentation is the first unused index if legality
# depends only on each part. Exercise. Why does IPv4 also need a count?
# Find two prefixes ending at the same index with different slots left.

def boundaries(s, legal):
    def neighbors(i):
        for j in range(i + 1, len(s) + 1):
            if legal(i, j):
                yield s[i:j], j
    return neighbors


if __name__ == "__main__":
    root = ((), frozenset("abc"))
    children = unfold(unused)
    tree = list(dfs(root, children))
    assert len(tree) == 16 and len({s for h, s in tree}) == 8
    assert check_projection(tree, children, lambda t: not t[1], lambda t: t[1])
    assert [h for h, s in tree if not s] == list(paths(root[1], unused, lambda s: not s))
    print("abc has 16 tree nodes, 8 states and 6 complete paths")

    root = ((), frozenset("abe"))
    tree = list(dfs(root, vowel_children))
    assert not check_projection(tree, vowel_children, lambda t: not t[1], lambda t: t[1])
    assert check_projection(tree, vowel_children, lambda t: not t[1], remember_vowel)
    assert list(paths(remember_vowel(root), safe_choices, lambda u: not u[0])) == [
        p for p in permutations("abe") if p[1] == "b"
    ]

    assert ["".join(p) for p in paths(0, membership("aa"), lambda i: i == 2)] == [
        "aa", "a", "a", ""
    ]
    assert len(list(paths((0, 2), choose(5), lambda u: u[1] == 0))) == 10
    parens = ["".join(p) for p in paths((0, 0), parentheses(3), lambda u: u == (3, 3))]
    assert parens == ["((()))", "(()())", "(())()", "()(())", "()()()"]
    print(parens)

    s = "catsanddog"
    words = {"cat", "cats", "and", "sand", "dog"}
    neighbors = boundaries(s, lambda i, j: s[i:j] in words)
    graph = [list(neighbors(i)) for i in range(len(s) + 1)]
    assert list(paths(0, neighbors, lambda u: u == len(s))) == list(
        paths(0, graph.__getitem__, lambda u: u == len(s))
    ) == [("cat", "sand", "dog"), ("cats", "and", "dog")]

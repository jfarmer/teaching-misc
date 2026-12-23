"""Five harder problems, ten partitions, one DFS.

    python3 partitioning_advanced.py                 # examples and checks
    python3 partitioning_advanced.py compare 1       # inline, side by side
    python3 partitioning_advanced.py factored 1      # same trees, shared DFS
    python3 partitioning_advanced.py compare 4 2     # show one column

    1   Distinct subsequences     Earliest witness or latest witness?
    2   Perfect matchings         Choose a partner or decide on one edge?
    3   Balanced parentheses      Next character or matching position?
    4   Topological orders        Next job or relative order of two jobs?
    5   Langford pairings         Fill a hole or place a pair?

Hand out the answers first. For each column, cover the code and ask
which bucket contains a particular answer. Then fill in the same blanks.

    def visit(state, result):
        if ____:
            yield result
            return
        for choice in ____:
            yield from visit(____, ____)

The two columns can use different coordinates for the very same answer.
In section 4 a branch can establish a fact without writing a single new
character of output. In section 3 one decision creates TWO smaller tasks.

Sections 1–5 inline DFS. Section 6 separates all ten child generators from
the traversal. These implementations favor visible invariants over speed.
Run with Python 3.10+ and the standard library.
"""

from itertools import combinations


# 1. DISTINCT SUBSEQUENCES
#
# Given a string, emit every distinct subsequence once, including "".
# There are eight index sets for aba, but two ways to spell a. For aaaa
# there are sixteen index sets and only five spellings.
#
# Why is it safe to discard the second a when choosing the FIRST letter?
# Anything following that later a also follows the earlier one. Moving
# the chosen a left cannot invalidate a continuation. Now reverse time.


# aba — Which letter starts the answer?
# stop   ""
# a      a, aa, ab, aba     use index 0
# b      b, ba              use index 1
def distinct_first(text, result=""):
    yield result
    seen = set()
    for i, x in enumerate(text):
        if x in seen:
            continue
        seen.add(x)
        yield from distinct_first(text[i + 1:], result + x)


# aba — Which letter ends the answer?
# stop   ""
# a      a, aa, ba, aba     use index 2
# b      b, ab              use index 1
def distinct_last(text, result=""):
    yield result
    seen = set()
    for i in reversed(range(len(text))):
        x = text[i]
        if x in seen:
            continue
        seen.add(x)
        yield from distinct_last(text[:i], x + result)


# Exercise. Move seen outside the recursion. Which repeated-letter answer
# disappears first? The set belongs to siblings competing for one bucket.
# Emitting at every node represents the choice to stop right here.


# 2. PERFECT MATCHINGS
#
# Pair every vertex exactly once using allowed edges. A matching is an
# unordered collection of edges. Input edges are ordered pairs of distinct
# comparable labels with the smaller endpoint first. Use frozensets for
# vertices, edges and results. Removing vertices makes all incident edges
# unavailable, even when those edges are still in the input collection.
#
# Try all six edges on A,B,C,D. Why would choosing ANY edge as the next
# pair produce each answer twice? What happens on six vertices?


# K4 — Who is A's partner?
# B    AB CD
# C    AC BD
# D    AD BC
def match_partner(vertices, edges, result=frozenset()):
    if not vertices:
        yield result
        return
    a = min(vertices)
    for b in sorted(vertices - {a}):
        if (a, b) in edges:
            rest = vertices - {a, b}
            yield from match_partner(rest, edges, result | {(a, b)})


# K4 — Is edge AB present?
# no     AC BD, AD BC       remove only the edge
# yes    AB CD             remove both vertices
def match_edge(vertices, edges, result=frozenset()):
    if not vertices:
        yield result
        return
    live = [e for e in edges if set(e) <= vertices]
    if not live:
        return
    edge = min(live)
    for take in (False, True):
        rest = vertices - set(edge) if take else vertices
        pairs = result | {edge} if take else result
        yield from match_edge(rest, edges - {edge}, pairs)


# The no branch consumes no vertices. What decreases anyway?
# Replace K4 by adjacent squares of a board and keep both functions
# unchanged. A domino tiling is a perfect matching of this graph.


# 3. BALANCED PARENTHESES
#
# Emit all balanced strings on n pairs. The first symbol is always '('.
# "What comes first?" has one answer at the root but becomes useful later.
# "Which close matches the first open?" already splits the root.
#
# The first function starts at (n, n), the numbers of unused opens and
# closes. The second starts at (n,), a tuple of unfinished tasks.
# An integer means "write this many pairs". A string is literal output.


# Three pairs, prefix "(" — What is next?
# (    ((())), (()()), (())()
# )    ()(()), ()()()
def brackets_next(state, result=""):
    opened, closed = state
    if closed == 0:
        yield result
        return
    for x in "()":
        if x == "(" and opened > 0:
            yield from brackets_next((opened - 1, closed), result + x)
        if x == ")" and closed > opened:
            yield from brackets_next((opened, closed - 1), result + x)


# Three pairs — Which close matches the first open?
# slot 2    ()(()), ()()()    no pairs inside
# slot 4    (())()            one pair inside
# slot 6    ((())), (()())    two pairs inside
def brackets_mate(tasks, result=""):
    if not tasks:
        yield result
        return
    task, rest = tasks[0], tasks[1:]
    if isinstance(task, str):
        yield from brackets_mate(rest, result + task)
        return
    if task == 0:
        yield from brackets_mate(rest, result)
        return
    for inside in range(task):
        after = task - inside - 1
        todo = (inside, ")", after) + rest
        yield from brackets_mate(todo, result + "(")


# For slot 4, write "(" and put (1, ")", 1) on the work list. There
# must be one balanced pair inside AND another after the closing symbol.
# Making them sibling alternatives would lose the product. Finishing the
# inside task before the outside task visits every combination once.
# Exercise. Trace the tasks for (()()). Which steps actually branch?


# 4. TOPOLOGICAL ORDERS
#
# Given jobs and prerequisite pairs, emit every legal schedule. Use a
# frozenset of distinct one-character names and a frozenset of pairs.
# Start with a DAG. In the second algorithm maintain its strict transitive
# closure. If A precedes B and B precedes C, A versus C is already settled.


def closure(jobs, edges):
    before = set(edges)
    for k in sorted(jobs):
        earlier = {a for a, b in before if b == k}
        later = {b for a, b in before if a == k}
        before.update((a, b) for a in earlier for b in later)
    if any((x, x) in before for x in jobs):
        raise ValueError("expected acyclic prerequisites")
    return frozenset(before)


def incomparable(jobs, before):
    for b, a in combinations(sorted(jobs, reverse=True), 2):
        if (a, b) not in before and (b, a) not in before:
            return a, b
    return None


def read_order(jobs, before):
    # In a total order, predecessor counts are exactly 0, 1, ..., n-1.
    def rank(x):
        return sum(b == x for a, b in before)
    return "".join(sorted(jobs, key=rank))


# A before C, B free — Which job runs first?
# A    ABC, ACB
# B    BAC
def order_source(jobs, edges, result=""):
    if not jobs:
        yield result
        return
    for x in sorted(jobs):
        if not any(b == x for a, b in edges):
            rest = frozenset(e for e in edges if e[0] != x)
            yield from order_source(jobs - {x}, rest, result + x)


# A before C, B free — Which of B and C is earlier?
# B < C    ABC, BAC
# C < B    ACB          A < B follows for free
def order_relation(jobs, edges):
    before = closure(jobs, edges)
    pair = incomparable(jobs, before)
    if pair is None:
        yield read_order(jobs, before)
        return
    a, b = pair
    for edge in ((a, b), (b, a)):
        yield from order_relation(jobs, before | {edge})


# ABC and BAC have different first jobs but share B < C.
# ABC and ACB start alike but disagree on B versus C.
# Exercise. Why can either orientation of an incomparable pair be added
# safely? Why could a test for the absence of a direct edge fail?
# Recomputing closure is deliberately expensive. Count incomparable pairs
# to prove termination even though the number of jobs never changes.


# 5. LANGFORD PAIRINGS
#
# Use each integer 1 through n twice, with exactly k entries BETWEEN the
# two k's. Keep mirror images distinct. A zero marks an empty slot.
# For n=3, start with (0,) * 6 and frozenset({1, 2, 3}).
#
# A placement is identified by its smaller index i and its label k.
# The second index is forced. Check that (2,3,1,2,1,3) really works.


def place(board, i, k):
    j = i + k + 1
    return board[:i] + (k,) + board[i + 1:j] + (k,) + board[j + 1:]


# n=3 — What occupies the leftmost hole?
# 1    empty bucket
# 2    231213
# 3    312132
def langford_hole(unused, board):
    if not unused:
        yield board
        return
    i = board.index(0)
    for k in sorted(unused):
        j = i + k + 1
        if j < len(board) and board[j] == 0:
            yield from langford_hole(unused - {k}, place(board, i, k))


# n=3 — Where does the first 3 go? Zero-based indices.
# 0    312132     reserve slots 0 and 4
# 1    231213     reserve slots 1 and 5
def langford_pair(unused, board):
    if not unused:
        yield board
        return
    k = max(unused)
    for i in range(len(board) - k - 1):
        j = i + k + 1
        if board[i] == board[j] == 0:
            yield from langford_pair(unused - {k}, place(board, i, k))


# Why must the leftmost hole be the FIRST occurrence of its label?
# Both occurrences of every used label are already present. This lets
# us reuse the slot-versus-occupant question from ordinary permutations.


# 6. SECOND PASS     Name the two blanks.
#
#     yield from dfs(root, children=____, is_answer=____)
#
# Both functions receive ONE node, the pair (result, state).
# children(node) yields immediate children, in order.
# is_answer(node) says whether to emit the current result.
# A node can emit AND have children.
# A dead end does neither. Which examples exhibit these two extremes?


def dfs(root, *, children, is_answer):
    def visit(node):
        result, state = node
        if is_answer(node):
            yield result
        for child in children(node):
            yield from visit(child)

    yield from visit(root)


def every_node(node):
    return True


def exhausted(node):
    result, state = node
    return not state


# 6A. Both roots hold ("", "aba"). Every prefix or suffix is an answer.


# aba — Use the earliest a. The remaining text is ba.
def by_first_letter(node):
    result, text = node
    seen = set()
    for i, x in enumerate(text):
        if x not in seen:
            seen.add(x)
            yield result + x, text[i + 1:]


# aba — Use the latest a. The remaining text is ab.
def by_last_letter(node):
    result, text = node
    seen = set()
    for i in reversed(range(len(text))):
        x = text[i]
        if x not in seen:
            seen.add(x)
            yield x + result, text[:i]


# Attach the next letter on the right.
def distinct_first_factored(text):
    root = ("", text)
    yield from dfs(root, children=by_first_letter, is_answer=every_node)


# Attach the previous letter on the left.
def distinct_last_factored(text):
    root = ("", text)
    yield from dfs(root, children=by_last_letter, is_answer=every_node)


# 6B. An isolated vertex means no children and no answer.


def all_paired(node):
    result, (vertices, edges) = node
    return not vertices


# AB chosen — C and D remain.
def by_partner(node):
    result, (vertices, edges) = node
    if not vertices:
        return
    a = min(vertices)
    for b in sorted(vertices - {a}):
        if (a, b) in edges:
            yield result | {(a, b)}, (vertices - {a, b}, edges)


# AB rejected — A and B still need partners.
def by_edge(node):
    result, (vertices, edges) = node
    live = [e for e in edges if set(e) <= vertices]
    if not live:
        return
    edge = min(live)
    for take in (False, True):
        rest = vertices - set(edge) if take else vertices
        pairs = result | {edge} if take else result
        yield pairs, (rest, edges - {edge})


# Fix A and try every legal partner.
def match_partner_factored(vertices, edges):
    root = (frozenset(), (vertices, edges))
    yield from dfs(root, children=by_partner, is_answer=all_paired)


# Fix AB and try both membership answers.
def match_edge_factored(vertices, edges):
    root = (frozenset(), (vertices, edges))
    yield from dfs(root, children=by_edge, is_answer=all_paired)


# 6C. Two different meanings of "finished". A pair of zero counters
# is a nonempty tuple in Python. Using exhausted for both would fail.


def no_symbols(node):
    result, counters = node
    return counters == (0, 0)


# Prefix "(" with two opens and three closes left — both moves work.
def by_symbol(node):
    result, (opened, closed) = node
    for x in "()":
        if x == "(" and opened > 0:
            yield result + x, (opened - 1, closed)
        if x == ")" and closed > opened:
            yield result + x, (opened, closed - 1)


# Match at slot 4 — inside, literal close, then outside.
def by_mate(node):
    result, tasks = node
    if not tasks:
        return
    task, rest = tasks[0], tasks[1:]
    if isinstance(task, str):
        yield result + task, rest
        return
    if task == 0:
        yield result, rest
        return
    for inside in range(task):
        after = task - inside - 1
        yield result + "(", (inside, ")", after) + rest


# (3, 3) means six symbols still to write.
def brackets_next_factored(state):
    root = ("", state)
    yield from dfs(root, children=by_symbol, is_answer=no_symbols)


# (3,) means one task of size three.
def brackets_mate_factored(tasks):
    root = ("", tasks)
    yield from dfs(root, children=by_mate, is_answer=exhausted)


# 6D. Keep the relation itself as the partial result in the second
# traversal. Translate a complete relation to a string only at the end.


def no_jobs(node):
    result, (jobs, edges) = node
    return not jobs


# With A before C, A and B are the possible sources.
def by_source(node):
    result, (jobs, edges) = node
    for x in sorted(jobs):
        if not any(b == x for a, b in edges):
            rest = frozenset(e for e in edges if e[0] != x)
            yield result + x, (jobs - {x}, rest)


# Decide B versus C. Adding C < B forces A < B too.
def by_relation(node):
    before, (jobs, pair) = node
    if pair is None:
        return
    a, b = pair
    for edge in ((a, b), (b, a)):
        updated = closure(jobs, before | {edge})
        yield updated, (jobs, incomparable(jobs, updated))


def total_order(node):
    before, (jobs, pair) = node
    return pair is None


# Remove one job per edge.
def order_source_factored(jobs, edges):
    root = ("", (jobs, edges))
    yield from dfs(root, children=by_source, is_answer=no_jobs)


# Keep every job. Resolve at least one comparison per edge.
def order_relation_factored(jobs, edges):
    before = closure(jobs, edges)
    root = (before, (jobs, incomparable(jobs, before)))
    for order in dfs(root, children=by_relation, is_answer=total_order):
        yield read_order(jobs, order)


# 6E. Same root, same answer predicate, different partition.


# Hole 0 gets a 2 — its twin occupies slot 3.
def by_hole(node):
    board, unused = node
    if not unused:
        return
    i = board.index(0)
    for k in sorted(unused):
        j = i + k + 1
        if j < len(board) and board[j] == 0:
            yield place(board, i, k), unused - {k}


# Pair of 3s — try slots (0,4) or (1,5).
def by_pair(node):
    board, unused = node
    if not unused:
        return
    k = max(unused)
    for i in range(len(board) - k - 1):
        j = i + k + 1
        if board[i] == board[j] == 0:
            yield place(board, i, k), unused - {k}


# Fix the hole. Vary the label.
def langford_hole_factored(unused, board):
    root = (board, unused)
    yield from dfs(root, children=by_hole, is_answer=exhausted)


# Fix the label. Vary the hole.
def langford_pair_factored(unused, board):
    root = (board, unused)
    yield from dfs(root, children=by_pair, is_answer=exhausted)


# 7. Classroom display and checks. Each variant carries its own root
# arguments so the two representations can differ even at the root.

K4 = frozenset("ABCD")
EDGES = frozenset(combinations(sorted(K4), 2))
JOBS = frozenset("ABC")
PRECEDENCE = frozenset({("A", "C")})
PAIRS = (frozenset({1, 2, 3}), (0,) * 6)

EXAMPLES = [
    ("Distinct subsequences", [
        (distinct_first, by_first_letter, distinct_first_factored, ("aba",)),
        (distinct_last, by_last_letter, distinct_last_factored, ("aba",)),
    ], {"", "a", "b", "aa", "ab", "ba", "aba"}),
    ("Perfect matchings", [
        (match_partner, by_partner, match_partner_factored, (K4, EDGES)),
        (match_edge, by_edge, match_edge_factored, (K4, EDGES)),
    ], {frozenset({("A", "B"), ("C", "D")}),
        frozenset({("A", "C"), ("B", "D")}),
        frozenset({("A", "D"), ("B", "C")})}),
    ("Balanced parentheses", [
        (brackets_next, by_symbol, brackets_next_factored, ((3, 3),)),
        (brackets_mate, by_mate, brackets_mate_factored, ((3,),)),
    ], {"((()))", "(()())", "(())()", "()(())", "()()()"}),
    ("Topological orders", [
        (order_source, by_source, order_source_factored, (JOBS, PRECEDENCE)),
        (order_relation, by_relation, order_relation_factored, (JOBS, PRECEDENCE)),
    ], {"ABC", "ACB", "BAC"}),
    ("Langford pairings", [
        (langford_hole, by_hole, langford_hole_factored, PAIRS),
        (langford_pair, by_pair, langford_pair_factored, PAIRS),
    ], {(2, 3, 1, 2, 1, 3), (3, 1, 2, 1, 3, 2)}),
]


def compare(number, *variants, factored=False):
    from inspect import getcomments, getsource
    from itertools import zip_longest

    if number not in range(1, 6) or any(i not in (1, 2) for i in variants):
        raise SystemExit("Choose a problem 1–5 and optional columns 1 or 2.")
    title, rows, _ = EXAMPLES[number - 1]
    chosen = [rows[i - 1] for i in (variants or (1, 2))]
    print(title, end="\n\n")
    if factored:
        print(getsource(dfs))

    def prepare(columns, align_loop=False):
        if align_loop:
            starts = [next(i for i, line in enumerate(col) if line.startswith("    for "))
                      for col in columns]
            for col, i in zip(columns, starts):
                col[i:i] = [""] * (max(starts) - i)
        return columns

    def show(columns):
        for line in zip_longest(*columns, fillvalue=""):
            print("    ".join(s.ljust(w) for s, w in zip(line, widths)).rstrip())
        print()

    blocks = [
        [getcomments(row[0]).splitlines() for row in chosen],
        prepare([getsource(row[1 if factored else 0]).splitlines() for row in chosen], True),
    ]
    if factored:
        blocks.append([getsource(row[2]).splitlines() for row in chosen])
    widths = [max(len(line) for block in blocks for line in block[i])
              for i in range(len(chosen))]
    for block in blocks:
        show(block)


def verify(number, *inputs):
    title, rows, expected = EXAMPLES[number - 1]
    reference = None
    for i, (inline, rule, factored, example) in enumerate(rows):
        args = inputs[i] if inputs else example
        outputs = list(inline(*args))
        assert outputs == list(factored(*args)), (inline.__name__, args)
        assert len(outputs) == len(set(outputs)), ("duplicate", inline.__name__, args)
        if reference is None:
            reference = set(outputs)
        assert set(outputs) == reference, (title, args)
        if not inputs:
            assert reference == expected
            print(f"  {inline.__name__:20}", outputs)
    return reference


def check():
    for n, (title, _, _) in enumerate(EXAMPLES, 1):
        print(title)
        verify(n)

    for text in ("", "aaaa", "banana", "abacaba"):
        verify(1, (text,), (text,))
    for size in range(5):
        vertices = frozenset(range(size))
        edges = frozenset(combinations(range(size), 2))
        verify(2, (vertices, edges), (vertices, edges))
    for n, count in enumerate((1, 1, 2, 5, 14, 42, 132)):
        assert len(verify(3, ((n, n),), ((n,),))) == count
    jobs = frozenset("ABCD")
    assert len(verify(4, (jobs, PRECEDENCE), (jobs, PRECEDENCE))) == 12
    for n, count in enumerate((1, 0, 0, 2, 2, 0, 0, 52)):
        root = (frozenset(range(1, n + 1)), (0,) * (2 * n))
        assert len(verify(5, root, root)) == count
    print("All checks passed.")


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 1:
        check()
    elif sys.argv[1] in ("compare", "factored") and len(sys.argv) >= 3:
        compare(*map(int, sys.argv[2:]), factored=sys.argv[1] == "factored")
    else:
        raise SystemExit("Usage: python3 partitioning_advanced.py [compare|factored N [COLUMN]]")

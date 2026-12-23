"""Getting your hands on a tree.

A given problem almost always has many suitable trees. Your job is to get your
hands on SOME suitable tree, by hook or by crook. Many folks talk about
backtracking in terms of "decision trees". That's one way to get your hands on a
tree, maybe even the most reliable single way, but not the only one.

Many backtracking problems are only easy to see as a "decision tree" in
hindsight. You come by the tree some other way, look at it, and see how it
corresponds to decisions you COULD make after the fact. But the decisions might
be awkward or unnatural, not the kind of thing you'd think of if you were asking
"What decisions WOULD I make, here?" in front of a novel problem.

We're going to present a different way to get your hands on a tree. It's more
theoretical / mathematical, but it has a nice practical benefit: you don't have
to have a flash of insight to get traction.


SORTING THE ANSWERS

Write down the answers to a small example and sort them into groups. Here are
the permutations of abc:

    abc  acb  bac  bca  cab  cba

Sort them by asking "Which letter is first?"

    a    abc  acb
    b    bac  bca
    c    cab  cba

Look at the group for b. Every answer in it starts with b, and what follows
is ac or ca: the permutations of ac. So the group is

    b + each permutation of ac

which contains a smaller copy of the problem we started with. Ask the same
question about that smaller problem and the group splits into smaller groups.
Keep going until each group holds a single answer. Groups inside groups form
a tree:

    all six
    ├── starts with a
    │   ├── starts with ab      abc
    │   └── starts with ac      acb
    ├── starts with b
    │   ├── starts with ba      bac
    │   └── starts with bc      bca
    └── starts with c
        ├── starts with ca      cab
        └── starts with cb      cba

Now sort the same six answers by asking "Where is the letter a?" instead, and
then "Where is the letter b?" inside each group:

    all six
    ├── a is first
    │   ├── b is second         abc
    │   └── b is third          acb
    ├── a is second
    │   ├── b is first          bac
    │   └── b is third          cab
    └── a is third
        ├── b is first          bca
        └── b is second         cba

This is a different tree with the same answers at its leaves. Either one will
do.

Both drawings stop once a group holds a single answer. The code below takes one
more step, to place the last letter.


WHAT A NODE IS

A node is a group of answers. To write one down we need two things:

    remaining    the smaller problem that is still unsolved
    result       the part of the answer that everything in the group shares

The group "b + each permutation of ac" is the pair ("ac", "b"). The root is
("abc", ""), because nothing is settled yet. A leaf such as ("", "bac") has
nothing remaining, so its result is an answer.

The pair is enough because it determines the whole group: find every answer to
the remaining problem and combine each one with result. How we arrived at the
node doesn't matter. If two nodes have the same remaining problem, the trees
below them have the same shape and only their results differ.

Sometimes it takes more than one value to describe the remaining problem. When
making change, it is both the coins we may still use and the amount we still
owe. If a choice made earlier limits the choices available later, the remaining
problem has to record that limit. The node is still one pair: what remains, and
what is settled.


WHAT THE CODE LOOKS LIKE

These are the two traversals you already know. Both visit every node and yield
the ones that are answers. When nodes can have any number of children, loop over
them:

    def dfs(node):
        if is_answer(node):
            yield node.value

        for child in node.children:
            yield from dfs(child)

When every node is either a leaf or has a left and a right child, name them:

    def dfs(node):
        if is_answer(node):
            yield node.value

        if is_leaf(node):
            return

        yield from dfs(node.left)
        yield from dfs(node.right)

Every recursive function in sections 1 to 4 visits its children in one of these
two ways. Which nodes are answers depends on the tree. Sometimes only the leaves
are. Sometimes every node is, including the ones with children. Some leaves are
dead ends and yield nothing.

The second version has to check for a leaf before it asks for node.left. The
first doesn't, because looping over no children does nothing. When a node is both
an answer and a leaf, one if can handle both: yield the result, then return.

There is no single correct tree for a problem. Decide what a node's children
are, then write code that visits exactly those. An if above a recursive call is
part of that decision: it says when a node has that child.

The tree is never stored anywhere. The function's arguments are the node, and
each recursive call computes one child:

    one function call      one node
    its arguments          what remains, then result
    one recursive call     one child
    yield result           this node is an answer

Above each function is the question it asks, the rule for a node's children, and
a table of the groups at the root. The Group column describes each child: its
result, and the remaining problem passed to the recursive call. The Contents
column lists the answers in that group.


RUNNING IT

    python3 partitioning_dfs_v2.py                # run the examples and checks
    python3 partitioning_dfs_v2.py compare 1      # section 1, side by side
    python3 partitioning_dfs_v2.py compare 3 1 2  # section 3, first and second
"""


# 1. PERMUTATIONS
#
# List every permutation of some distinct letters.
#
# A permutation matches letters with positions. We can pick a position and ask
# which letter goes there, or pick a letter and ask which position it takes.


# abc: Which letter is first?
#
# Each node has one child for every remaining letter.
#
#   First? | Group                      | Contents
#   -------+----------------------------+---------
#   a        a + each permutation of bc   abc, acb
#   b        b + each permutation of ac   bac, bca
#   c        c + each permutation of ab   cab, cba
def perm_first(letters, result=""):
    if not letters:
        yield result
        return

    for i, letter in enumerate(letters):
        rest = letters[:i] + letters[i + 1:]
        yield from perm_first(rest, result + letter)


# abc: Where is the letter a?
#
# Each node has one child for every open position.
#
#   Where? | Group                                | Contents
#   -------+--------------------------------------+---------
#   0        a__ filled by each permutation of bc   abc, acb
#   1        _a_ filled by each permutation of bc   bac, cab
#   2        __a filled by each permutation of bc   bca, cba
def perm_position(letters, result=None):
    if result is None:
        result = "_" * len(letters)

    if not letters:
        yield result
        return

    first, rest = letters[0], letters[1:]
    for i, letter in enumerate(result):
        if letter == "_":
            yield from perm_position(rest, result[:i] + first + result[i + 1:])


# In perm_first the children have different letters remaining: bc, ac and ab. In
# perm_position they all have bc remaining, and differ only in where a went.
# There are always exactly as many open positions as remaining letters.
#
# Both combine result with a permutation of the remaining letters. perm_first
# appends it. perm_position puts its letters in the open positions, in order.


# 2. SUBSEQUENCES
#
# List every subsequence of some distinct letters, including the empty one.
# The letters keep their original order.
#
# "Is a present?" is no help with permutations, because the answer is always
# yes. All six would land in one group, and we'd be back where we started.
# Subsequences can leave a out, so here the question splits them in two.


# abc: Which letter is first?
#
# Each node is an answer, and has one child for every
# remaining letter.
#
#   First? | Group                      | Contents
#   -------+----------------------------+---------------
#   none     the empty subsequence        ""
#   a        a + each subsequence of bc   a, ab, abc, ac
#   b        b + each subsequence of c    b, bc
#   c        c + each subsequence of ""   c
def sub_first(letters, result=""):
    yield result

    for i, letter in enumerate(letters):
        rest = letters[i + 1:]
        yield from sub_first(rest, result + letter)


# abc: Is a present?
#
# Each node has two children, no and yes, until no
# letters remain.
#
#   Present? | Group                      | Contents
#   ---------+----------------------------+---------------
#   no         each subsequence of bc       "", c, b, bc
#   yes        a + each subsequence of bc   a, ac, ab, abc
def sub_contains(letters, result=""):
    if not letters:
        yield result
        return

    first, rest = letters[0], letters[1:]

    # Exclude the first letter
    yield from sub_contains(rest, result)

    # Include the first letter
    yield from sub_contains(rest, result + first)


# Compare sub_first with perm_first. The loops differ only in rest. If a
# permutation starts with b, then a still has to appear later. If a subsequence
# starts with b, then a was skipped and can't come back.
#
# In sub_first every node is an answer, because a subsequence may stop at any
# point. The node for b yields b, and its child yields bc. In sub_contains only
# the leaves are answers, once every letter has been decided.
#
# The two trees are related. Follow sub_contains through no, no, yes: skip a,
# skip b, include c. In sub_first that whole path is one step, from the root to
# its child c.


# 3. COMBINATION SUM
#
# Given distinct positive coins in increasing order, list every way to reach a
# target. Each coin can be used any number of times. Order doesn't matter, so
# we write each combination from smallest coin to largest.
#
# What remains has two parts: the coins we may still use and the target we still
# have to reach. In the tables, 235 is short for (2, 3, 5).


# 10 from 2, 3, 5: Which coin is first?
#
# Each node has one child for every remaining coin that still fits.
#
#   First? | Group                               | Contents
#   -------+-------------------------------------+-----------------
#   2        2 + each way to make 8 from 2, 3, 5   22222, 2233, 235
#   3        3 + each way to make 7 from 3, 5      (none)
#   5        5 + each way to make 5 from 5         55
def sum_first(coins, target, result=()):
    if target == 0:
        yield result
        return

    for i, coin in enumerate(coins):
        if coin <= target:
            rest = coins[i:]
            yield from sum_first(rest, target - coin, result + (coin,))


# Here is the tree for making 4 from 2, 3, 5. Each node shows the coin we just
# took and the target that remains.
#
#     target 4
#     ├── take 2, target 2
#     │   └── take 2, target 0      22
#     └── take 3, target 1          nothing fits
#
# Sometimes the code is easier to follow or more compact if we keep the rule for
# children simple and generate extra leaves that are easy to rule out. Here, we
# can say "Each node has one child for every remaining coin, whether or not it
# fits." Then leaves come in two flavors: we hit the target or we overshot it.
#
#     target 4
#     ├── take 2, target 2
#     │   ├── take 2, target 0      22
#     │   ├── take 3, target -1     overshot
#     │   └── take 5, target -3     overshot
#     ├── take 3, target 1
#     │   ├── take 3, target -2     overshot
#     │   └── take 5, target -4     overshot
#     └── take 5, target -1         overshot
#
# The question is the same and so are the answers, but this is a different tree.


# 10 from 2, 3, 5: Which coin is first?
#
# Each node has one child for every remaining coin (period).
#
#   First? | Group                               | Contents
#   -------+-------------------------------------+-----------------
#   2        2 + each way to make 8 from 2, 3, 5   22222, 2233, 235
#   3        3 + each way to make 7 from 3, 5      (none)
#   5        5 + each way to make 5 from 5         55
def sum_first_all(coins, target, result=()):
    if target == 0:
        yield result
        return
    if target < 0:
        return

    for i, coin in enumerate(coins):
        rest = coins[i:]
        yield from sum_first_all(rest, target - coin, result + (coin,))


# The tree for sum_contains also uses the simple rule: including a coin is always
# a child, even when it overshoots.


# 10 from 2, 3, 5: Is 2 present?
#
# Each node has two children, no and yes, until we hit the
# target, overshoot it, or run out of coins.
#
#   Present? | Group                               | Contents
#   ---------+-------------------------------------+-----------------
#   no         each way to make 10 from 3, 5         55
#   yes        2 + each way to make 8 from 2, 3, 5   235, 2233, 22222
def sum_contains(coins, target, result=()):
    if target == 0:
        yield result
        return
    if target < 0 or not coins:
        return

    first, rest = coins[0], coins[1:]

    # Exclude the first coin
    yield from sum_contains(rest, target, result)

    # Include one copy of the first coin, and allow more
    yield from sum_contains(coins, target - first, result + (first,))


# 10 from 2, 3, 5: How many 2s?
#
# Each node has one child for every number of copies that fits.
#
#   Count? | Group                                | Contents
#   -------+--------------------------------------+---------
#   0        each way to make 10 from 3, 5          55
#   1        2 + each way to make 8 from 3, 5       235
#   2        22 + each way to make 6 from 3, 5      2233
#   3        222 + each way to make 4 from 3, 5     (none)
#   4        2222 + each way to make 2 from 3, 5    (none)
#   5        22222 + each way to make 0 from 3, 5   22222
def sum_count(coins, target, result=()):
    if target == 0:
        yield result
        return
    if not coins:
        return

    first, rest = coins[0], coins[1:]
    for count in range(target // first + 1):
        yield from sum_count(rest, target - count * first, result + (first,) * count)


# Compare sum_first_all with sub_first. Apart from the target, the loops differ
# only in rest. A coin can be reused, so rest is coins[i:] and still includes the
# coin we just took. In sub_first it is letters[i + 1:]. The answers differ too:
# every node in sub_first, and only the nodes that hit the target in
# sum_first_all.
#
# Compare sum_contains with sub_contains. Excluding a coin removes it from the
# coins we may use. Including a coin leaves it there.
#
# sum_count decides everything about one coin in a single step. Two 2s are one
# step in sum_count. In sum_contains they take three: yes, yes, no.
#
# Suppose you had only so many of each coin. Which function would be the
# easiest to change?


# 4. WORD BREAK II
#
# Split some text into words from a given set. List every resulting sentence.
#
#     pineapplepenapple    pine apple pen apple
#                          pine applepen apple
#                          pineapple pen apple
#
# The sentences differ only in where the text is cut, so we ask about cuts.
# The tables split aaaa using the words a and aa, with | marking each cut.
#
# The set of words is an argument, but it is the same at every node.


# aaaa: Where is the first cut?
#
# Each node has one child for every word the text starts with.
#
#   First cut? | Group                      | Contents
#   -----------+----------------------------+------------------------
#   after 1      a + each sentence from aaa   a|a|a|a, a|a|aa, a|aa|a
#   after 2      aa + each sentence from aa   aa|a|a, aa|aa
def words_first(text, words, result=()):
    if not text:
        yield result
        return

    for i in range(1, len(text) + 1):
        first, rest = text[:i], text[i:]
        if first in words:
            yield from words_first(rest, words, result + (first,))


# aaaa: Where is the last cut?
#
# Each node has one child for every word the text ends with.
#
#   Last cut? | Group                      | Contents
#   ----------+----------------------------+------------------------
#   after 2     each sentence from aa + aa   aa|aa, a|a|aa
#   after 3     each sentence from aaa + a   a|aa|a, aa|a|a, a|a|a|a
def words_last(text, words, result=()):
    if not text:
        yield result
        return

    for i in range(len(text)):
        rest, last = text[:i], text[i:]
        if last in words:
            yield from words_last(rest, words, (last,) + result)


# aaaa: Is there a cut after 1?
#
# Each node has a no child if there is a later place to cut,
# and a yes child if cutting after i makes a word.
#
#   Cut? | Group                                   | Contents
#   -----+-----------------------------------------+------------------------
#   no     each sentence from aaaa not cut after 1   aa|aa, aa|a|a
#   yes    a + each sentence from aaa                a|aa|a, a|a|aa, a|a|a|a
def words_cut(text, words, i=1, result=()):
    if not text:
        yield result
        return

    first, rest = text[:i], text[i:]

    # Don't cut after i
    if i < len(text):
        yield from words_cut(text, words, i + 1, result)

    # Cut after i
    if first in words:
        yield from words_cut(rest, words, 1, result + (first,))


# words_first settles the sentence from left to right, so it appends each word.
# words_last settles it from right to left, so it prepends each word.
#
# words_cut is the yes/no version of words_first, just as sub_contains is the
# yes/no version of sub_first. Answering no leaves the text as it was, so the
# text alone doesn't describe what remains. We also have to record which cuts
# have been ruled out. That is why what remains has two parts here: text and i.
#
# Both "pine apple" and "pineapple" leave penapple. Those two nodes have the
# same text remaining, so the trees below them have the same shape. If we only wanted to
# count the sentences, how much of that work could we avoid repeating?


# 5. CONSECUTIVE NUMBERS SUM
#
# Write n as a sum of one or more consecutive positive integers.
#
#     15    15
#           7 + 8
#           4 + 5 + 6
#           1 + 2 + 3 + 4 + 5
#
# Here one question settles the entire answer. Each group holds at most one sum,
# so nothing remains to be solved. The tree is a root with leaves below it, and
# visiting them takes a loop with no recursion.


# 15: How many terms?
#
# The root has one child for every length short enough to fit.
#
#   Terms? | Group                | Contents
#   -------+----------------------+------------------
#   1        the sum with 1 term    15
#   2        the sum with 2 terms   7 + 8
#   3        the sum with 3 terms   4 + 5 + 6
#   4        the sum with 4 terms   (none)
#   5        the sum with 5 terms   1 + 2 + 3 + 4 + 5
def consecutive_length(n):
    for length in range(1, n + 1):
        # 1 + 2 + ... + length is the smallest sum with this many terms
        if length * (length + 1) // 2 > n:
            break

        # n = length * start + (0 + 1 + ... + (length - 1))
        start, remainder = divmod(n - length * (length - 1) // 2, length)
        if remainder == 0:
            yield tuple(range(start, start + length))


# 15: What is the first term?
#
# The root has one child for every first term from 1 to 15.
# The ones not shown have no sum.
#
#   First? | Group                    | Contents
#   -------+--------------------------+------------------
#   1        the sum starting with 1    1 + 2 + 3 + 4 + 5
#   4        the sum starting with 4    4 + 5 + 6
#   7        the sum starting with 7    7 + 8
#   15       the sum starting with 15   15
def consecutive_first(n):
    for start in range(1, n + 1):
        stop = start
        total = 0
        while total < n:
            total += stop
            stop += 1

        if total == n:
            yield tuple(range(start, stop))


# The first question is better for computing. It has about sqrt(2n) groups to
# check, and arithmetic settles each one. The second has n groups, and each
# takes a loop to settle.


# 6. ONE TRAVERSAL, MANY TREES
#
# Every node in sections 1 to 4 is a pair, so we can write the traversal once
# and pass in the two parts that change: how to get from a node to its children,
# and which nodes are answers.
#
# dfs is the first traversal from the top of the file. Each children function
# below yields the same pairs that its counterpart passed to recursive calls.


def dfs(node, children, is_answer):
    remaining, result = node
    if is_answer(remaining):
        yield result

    for child in children(node):
        yield from dfs(child, children, is_answer)


# The children in sub_first
def sub_first_children(node):
    letters, result = node
    for i, letter in enumerate(letters):
        rest = letters[i + 1:]
        yield (rest, result + letter)


# The children in sub_contains
def sub_contains_children(node):
    letters, result = node
    if not letters:
        return

    first, rest = letters[0], letters[1:]

    # Exclude the first letter
    yield (rest, result)

    # Include the first letter
    yield (rest, result + first)


def always(remaining):
    return True


def nothing_remains(remaining):
    return not remaining


# Both of these list the subsequences of abc, starting from the same root:
#
#     dfs(("abc", ""), sub_first_children, always)
#     dfs(("abc", ""), sub_contains_children, nothing_remains)
#
# What happens if you swap always and nothing_remains?
#
# Try writing children and is_answer for the other functions. In sum_contains, a
# node that has reached the target may still have coins it could exclude. What
# goes wrong if its children function doesn't check for that?


EXAMPLES = [
    ("Permutations", (perm_first, perm_position), ("abc",),
     ("abc", "acb", "bac", "bca", "cab", "cba")),
    ("Subsequences", (sub_first, sub_contains), ("abc",),
     ("", "a", "ab", "abc", "ac", "b", "bc", "c")),
    ("Combination Sum", (sum_first, sum_first_all, sum_contains, sum_count),
     ((2, 3, 5), 10), ((2, 2, 2, 2, 2), (2, 2, 3, 3), (2, 3, 5), (5, 5))),
    ("Word Break II", (words_first, words_last, words_cut),
     ("pineapplepenapple", {"pine", "apple", "pen", "applepen", "pineapple"}),
     (("pine", "apple", "pen", "apple"), ("pine", "applepen", "apple"),
      ("pineapple", "pen", "apple"))),
    ("Consecutive Numbers Sum", (consecutive_length, consecutive_first), (15,),
     ((15,), (7, 8), (4, 5, 6), (1, 2, 3, 4, 5))),
]


def compare(number, *variants):
    from inspect import getcomments, getsource
    from itertools import zip_longest

    if not 1 <= number <= len(EXAMPLES):
        raise SystemExit(f"Pick a section from 1 to {len(EXAMPLES)}.")
    title, functions, _, _ = EXAMPLES[number - 1]
    if any(not 1 <= v <= len(functions) for v in variants):
        raise SystemExit(f"Pick functions from 1 to {len(functions)}.")
    if variants:
        functions = [functions[v - 1] for v in variants]

    tables = [getcomments(f).splitlines() for f in functions]
    sources = [getsource(f).splitlines() for f in functions]
    table_height = max(map(len, tables))

    # Pad the tables so that every def starts on the same row.
    columns = [table + [""] * (table_height - len(table)) + source
               for table, source in zip(tables, sources)]
    widths = [max(map(len, column)) for column in columns]

    print(title, end="\n\n")
    for row in zip_longest(*columns, fillvalue=""):
        print("    ".join(line.ljust(w) for line, w in zip(row, widths)).rstrip())


def check():
    for title, functions, args, expected in EXAMPLES:
        print(title)
        for f in functions:
            answers = list(f(*args))
            # Compare sorted lists, because sets would hide duplicates.
            assert sorted(answers) == sorted(expected), f.__name__
            print(f"  {f.__name__:18}", answers)
        print()

    for f in (perm_first, perm_position, sub_first, sub_contains):
        assert list(f("")) == [""]
    for f in (sum_first, sum_first_all, sum_contains, sum_count):
        assert list(f((), 0)) == [()]
        assert list(f((2, 4), 3)) == []
    for f in (words_first, words_last, words_cut):
        assert list(f("", set())) == [()]
        assert list(f("catsandog", {"cat", "cats", "and", "sand", "dog"})) == []
        assert len(list(f("aaaa", {"a", "aa"}))) == 5
    for n in range(1, 51):
        assert list(consecutive_first(n)) == list(consecutive_length(n))[::-1]

    root = ("abc", "")
    assert list(dfs(root, sub_first_children, always)) == list(sub_first("abc"))
    assert list(dfs(root, sub_contains_children, nothing_remains)) == list(sub_contains("abc"))


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 1:
        check()
    elif sys.argv[1] == "compare" and len(sys.argv) >= 3:
        compare(*map(int, sys.argv[2:]))
    else:
        raise SystemExit("Usage: python3 partitioning_dfs_v2.py [compare SECTION [FUNCTION ...]]")

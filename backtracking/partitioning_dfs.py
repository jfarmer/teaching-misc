"""Five problems, twelve trees, one traversal.

    python3 partitioning_dfs.py             # examples and self-checks
    python3 partitioning_dfs.py compare 1   # actual source side by side
    python3 partitioning_dfs.py compare 2   # try 3 and 4 as well
    python3 partitioning_dfs.py compare 3 1 3  # just variants 1 and 3

    python3 partitioning_dfs.py compare 5   # consecutive sums by length and start
    python3 partitioning_dfs.py factored 3  # compare extracted partitions

A recursive partition gives you a tree. We know what DFS on a tree looks like.

    def dfs(node):
        if complete(node):
            yield answer(node)
            return

        for child in children(node):
            yield from dfs(child)

Put this on the board first. A node describes all the answers still
possible given what we've already established. The root describes them all.
No children and no answer? That's a dead end.

    def permutations(letters, result=""):
        if ____:
            yield result
            return

        for ____ in ____:
            yield from permutations(____, ____)

Three blanks to think about, even when the syntax changes.

    1. When do I have an answer?
    2. What question about a completed answer determines its child bucket?
    3. For each possible reply, what's left and what did I just learn?

Sections 1–4 inline DFS with the answer so far as the final argument.
Section 5 asks what happens when one question settles the whole answer.
Section 6 factors out the partitions. Immutable strings and tuples give siblings independent
histories. Read the arguments of each recursive call as a child's address.

A generator call alone doesn't visit a subtree. 'yield from' walks it and
passes every answer back to our caller. Try predicting the first two
answers in traversal order before running each example.
"""


# 1. PERMUTATIONS     All arrangements of distinct letters.
#
# Can we split on "contains a"? Every answer says yes.
#
# Sort the same six cards twice. Which bucket contains bac each time?
# Slots are numbered from zero. Filling a slot needn't extend a prefix.


# abc — Which letter is first?
# a    abc, acb
# b    bac, bca
# c    cab, cba
def perm_first(letters, result=""):
    if not letters:
        yield result
        return

    for i, x in enumerate(letters):
        rest = letters[:i] + letters[i + 1:]
        yield from perm_first(rest, result + x)


# abc — Where is the letter a?
# 0    abc, acb
# 1    bac, cab
# 2    bca, cba
def perm_position(letters, result=None):
    if result is None:
        result = (None,) * len(letters)
    if not letters:
        yield "".join(result)
        return

    for i, slot in enumerate(result):
        if slot is None:
            filled = result[:i] + (letters[0],) + result[i + 1:]
            yield from perm_position(letters[1:], filled)


# In both trees a path assigns a bijection between slots and letters.
# The first fixes the slot and varies the letter. The second fixes the
# letter and varies the slot. No two children can contain the same answer.


# 2. SUBSEQUENCES     Preserve input order. Include the empty string.
#
# Compare sub_first with perm_first. If we start with b, what happened
# to a? Why does sub_first emit a result even when letters remain?


# abc — Which letter is first?
# stop    ""
# a       a, ab, ac, abc
# b       b, bc
# c       c
def sub_first(letters, result=""):
    yield result

    for i, x in enumerate(letters):
        rest = letters[i + 1:]
        yield from sub_first(rest, result + x)


# abc — Is a present?
# no     "", b, c, bc
# yes    a, ab, ac, abc
def sub_contains(letters, result=""):
    if not letters:
        yield result
        return

    for take in (False, True):
        extra = letters[0] if take else ""
        yield from sub_contains(letters[1:], result + extra)


# In sub_first the unconditional yield is the singleton "stop here"
# bucket. Other children ask which letter comes next. In sub_contains
# stopping early would duplicate the path that skips every remaining item.
#
# Try length as a third question. For abc the bucket sizes are 1,3,3,1.
# Three cannot be 2**m, so the middle buckets require a different
# subproblem, such as choosing exactly k indices. Distinct letters keep
# the board legible. With repeats both functions enumerate index choices.


# 3. COMBINATION SUM     Unlimited copies, positive distinct sorted coins.
#
# Represent each combination in nondecreasing order. For (2,3,5) and 10:
#
# Use 235 as shorthand for (2, 3, 5). Some proposed buckets are empty.
#
# Fill this in before reading. Which of coins[i:], coins[i+1:] and
# coins[:i] + coins[i+1:] belongs in the first blank?
#
#     for i, coin in enumerate(coins):
#         if coin <= target:
#             yield from sum_first(____, ____, result + (coin,))


# 10 from 2,3,5 — Which coin is first?
# 2    22222, 2233, 235
# 3    no answers
# 5    55
def sum_first(coins, target, result=()):
    if target == 0:
        yield result
        return

    for i, coin in enumerate(coins):
        if coin <= target:
            rest = coins[i:]
            yield from sum_first(rest, target - coin, result + (coin,))


# 10 from 2,3,5 — Is 2 present?
# no     55
# yes    22222, 2233, 235
def sum_contains(coins, target, result=()):
    if target == 0:
        yield result
        return
    if not coins:
        return

    for take in (False, True):
        if take and coins[0] > target:
            continue
        rest = coins if take else coins[1:]
        extra = (coins[0],) if take else ()
        cost = coins[0] if take else 0
        yield from sum_contains(rest, target - cost, result + extra)


# 10 from 2,3,5 — How many copies of 2?
# 0    55
# 1    235
# 2    2233
# 3,4  no answers for either count
# 5    22222
def sum_multiplicity(coins, target, result=()):
    if target == 0:
        yield result
        return
    if not coins:
        return

    for k in range(target // coins[0] + 1):
        rest = coins[1:]
        extra = (coins[0],) * k
        cost = coins[0] * k
        yield from sum_multiplicity(rest, target - cost, result + extra)


# Compare the last two. "Contains" consumes ONE copy in the yes branch.
# A no removes the denomination. Asking for k consumes ALL k copies
# and removes the denomination immediately. One multiway branch replaces
# a run of yes answers followed by no (or by reaching target zero).
#
# Exercise. Which version most naturally handles a bounded stock of coins?
# What upper bound would you use for k?


# 4. WORD BREAK II     All sentences using nonempty dictionary words.
#
#     Input      pineapplepenapple
#     Answers    pine apple pen apple
#                pine applepen apple
#                pineapple pen apple
#
# Ask about spaces, since that's exactly what varies between the answers.
# First space? After pine or pineapple. Last space? All three happen to
# end in apple. A partition may have one live child here and branch later.
# Or use the subsequence question. Does the set of cuts contain gap i?
#
#     def words_first(text, words, result=()):
#         if ____:
#             yield result
#             return
#         for i in ____:
#             if ____:
#                 yield from words_first(____, words, ____)
#
# For the bucket examples use aaaa with words {a, aa}. All five
# sentences fit on a few lines. The bar separates consecutive words.
# Use tuples of words throughout. Join them only when showing the answer.


# aaaa with {a, aa} — Where is the first cut?
# after 1    a|a|a|a, a|a|aa, a|aa|a
# after 2    aa|a|a, aa|aa
def words_first(text, words, result=()):
    if not text:
        yield result
        return

    for i in range(1, len(text) + 1):
        word = text[:i]
        if word in words:
            yield from words_first(text[i:], words, result + (word,))


# aaaa with {a, aa} — Where is the last cut?
# after 2    a|a|aa, aa|aa
# after 3    a|a|a|a, a|aa|a, aa|a|a
def words_last(text, words, result=()):
    if not text:
        yield result
        return

    for i in range(len(text)):
        word = text[i:]
        if word in words:
            yield from words_last(text[:i], words, (word,) + result)


# aaaa with {a, aa} — Cut after character 1?
# no     aa|aa, aa|a|a
# yes    a|aa|a, a|a|aa, a|a|a|a
def words_cut(text, words, i=1, result=()):
    if not text:
        yield result
        return

    for cut in (False, True):
        if not cut and i < len(text):
            yield from words_cut(text, words, i + 1, result)
        if cut and text[:i] in words:
            yield from words_cut(text[i:], words, 1, result + (text[:i],))


# In words_cut, i is the length of the word under consideration. A no
# keeps the entire suffix and tries a longer word. A yes consumes the
# word and resets i. At the end a cut is compulsory. Compare with
# sum_contains and sum_multiplicity. What sequence of binary decisions
# does one edge of words_first compress?
#
# Follow-up. Both "pine apple" and "pineapple" leave "penapple".
# Would marking that suffix visited lose an answer? Could we instead
# cache the number of ways to finish it? That's the entry point to DP.


# 5. CONSECUTIVE NUMBERS SUM     Write n as a sum of consecutive
# positive integers. Include the one-term sum. Enumerate the answers
# so we can see the buckets. LC 829 asks only for their count.
#
# Return to length. For permutations it was fixed. For subsequences
# it gave us combinations. Here, if I tell you k, can you recover a?
#
#     n = a + (a+1) + ... + (a+k-1) = k*a + k*(k-1)/2
#
# Subtract the staircase 0,1,...,k-1. The remainder must split into
# k equal positive shares. Stop when even 1+2+...+k exceeds n.


# 15 — How many terms?
# 1    15
# 2    7+8
# 3    4+5+6
# 4    empty (9/4 is not an integer)
# 5    1+2+3+4+5
def consecutive_length(n):
    for k in range(1, n + 1):
        if k * (k + 1) // 2 > n:
            break
        a, remainder = divmod(n - k * (k - 1) // 2, k)
        if remainder == 0:
            yield tuple(range(a, a + k))


# 15 — What is the first term?
# 1     1+2+3+4+5
# 4     4+5+6
# 7     7+8
# 15    15
# All other starts overshoot.
def consecutive_first(n):
    for a in range(1, n + 1):
        total = 0
        stop = a
        while total < n:
            total += stop
            stop += 1
        if total == n:
            yield tuple(range(a, stop))


# Both partitions give a tree of height one. The for loop visits its
# children directly. The inner while tests ONE proposed start. It never
# branches because a consecutive sequence has a forced next term.
# Count only? Length needs O(sqrt(n)) tests and O(1) auxiliary words
# if we increment a counter instead of materializing each answer.


# 6. SECOND PASS     Give the partition its own function.
#
# Place perm_first beside the two functions below. Each recursive call
# used to name the next node with its arguments. Yield that node instead.
# DFS now owns every recursive call. A node is (result, state).
#
#     yield from perm_first(rest, result + x)
#                         becomes
#     yield (result + x, rest)
#
# A node can be both an answer and a parent. This is why the yield in
# dfs has no return after it. A leaf is simply a node with no children.


def dfs(node, children, is_answer):
    result, state = node
    if is_answer(state):
        yield result

    for child in children(node):
        yield from dfs(child, children, is_answer)


def exhausted(state):
    return not state


# 6A. Permutations. Cover up dfs. Can you list the immediate children
# of ("", "abc") without constructing even one complete permutation?


# abc — Which letter is first?
# Fix b in slot 0. Arrange ac in the free slots.
def by_first_unused(node):
    result, letters = node
    for i, x in enumerate(letters):
        rest = letters[:i] + letters[i + 1:]
        yield result + x, rest


# abc — Where is the letter a?
# Fix a in slot 1. Arrange bc around it.
def by_position(node):
    result, letters = node
    if not letters:
        return
    for i, slot in enumerate(result):
        if slot is None:
            filled = result[:i] + (letters[0],) + result[i + 1:]
            yield filled, letters[1:]


# Fix b in slot 0. Arrange ac in the free slots.
def perm_first_factored(letters):
    root = ("", letters)
    yield from dfs(root, by_first_unused, exhausted)


# Fix a in slot 1. Arrange bc around it.
def perm_position_factored(letters):
    root = ((None,) * len(letters), letters)
    for slots in dfs(root, by_position, exhausted):
        yield "".join(slots)


# 6B. Subsequences. Identical roots. Which nodes get reported?
# Try interchanging the two predicates on input "ab" and predict the
# missing or repeated answers. Only the tree and predicate have changed.


# abc — Which letter is first?
# Start with b. Only c is still available.
def by_first_selected(node):
    result, letters = node
    for i, x in enumerate(letters):
        rest = letters[i + 1:]
        yield result + x, rest


# abc — Is a present?
# Keep or omit a. Both children still consider bc.
def by_membership(node):
    result, letters = node
    if not letters:
        return
    for take in (False, True):
        extra = letters[0] if take else ""
        yield result + extra, letters[1:]


def every_node(state):
    return True


# Start with b. Only c is still available.
def sub_first_factored(letters):
    root = ("", letters)
    yield from dfs(root, by_first_selected, every_node)


# Keep or omit a. Both children still consider bc.
def sub_contains_factored(letters):
    root = ("", letters)
    yield from dfs(root, by_membership, exhausted)


# 6C. Combination Sum. The remaining coins alone don't determine the
# residual problem. Bundle the outstanding amount with them.
#
# A subtlety when extracting children: sum_contains and sum_multiplicity
# used to return at target zero. If we keep skipping denominations after
# reaching zero, we'll emit the same answer again. Stop branching there.


# 10 from 2,3,5 — Which coin is first?
# Start with 3. Make 7 using only 3 and 5.
def by_first_coin(node):
    result, (coins, target) = node
    for i, coin in enumerate(coins):
        if coin <= target:
            yield result + (coin,), (coins[i:], target - coin)


# 10 from 2,3,5 — Is 2 present?
# Take one 2. Make 8 with 2 still available.
def by_coin_membership(node):
    result, (coins, target) = node
    if target == 0 or not coins:
        return
    for take in (False, True):
        if take and coins[0] > target:
            continue
        rest = coins if take else coins[1:]
        extra = (coins[0],) if take else ()
        cost = coins[0] if take else 0
        yield result + extra, (rest, target - cost)


# 10 from 2,3,5 — How many copies of 2?
# Take exactly two 2s. Make 6 using only 3 and 5.
def by_multiplicity(node):
    result, (coins, target) = node
    if target == 0 or not coins:
        return
    for k in range(target // coins[0] + 1):
        rest = coins[1:]
        extra = (coins[0],) * k
        cost = coins[0] * k
        yield result + extra, (rest, target - cost)


def paid(state):
    coins, target = state
    return target == 0


# Start with 3. Make 7 using only 3 and 5.
def sum_first_factored(coins, target):
    root = ((), (coins, target))
    yield from dfs(root, by_first_coin, paid)


# Take one 2. Make 8 with 2 still available.
def sum_contains_factored(coins, target):
    root = ((), (coins, target))
    yield from dfs(root, by_coin_membership, paid)


# Take exactly two 2s. Make 6 using only 3 and 5.
def sum_multiplicity_factored(coins, target):
    root = ((), (coins, target))
    yield from dfs(root, by_multiplicity, paid)


# 6D. Word Break II. Take one more step. Where in the partition itself
# does the dictionary appear? Nowhere. Generate potential cuts and let
# a predicate decide which completed parts are legal.
#
# Each outer function configures a rule once. Its inner children function
# is what DFS calls at every node. The dictionary stays fixed throughout.


# aaaa with {a, aa} — Where is the first cut?
# Take aa on the left. Segment the suffix aa.
def by_first_boundary(legal):
    def children(node):
        result, text = node
        for i in range(1, len(text) + 1):
            word = text[:i]
            if legal(word):
                yield result + (word,), text[i:]
    return children


# aaaa with {a, aa} — Where is the last cut?
# Take aa on the right. Segment the prefix aa.
def by_last_boundary(legal):
    def children(node):
        result, text = node
        for i in range(len(text)):
            word = text[i:]
            if legal(word):
                yield (word,) + result, text[:i]
    return children


# aaaa with {a, aa} — Cut after character 1?
# Skip gap 1. Test gap 2 with the same text.
def by_boundary_membership(legal):
    def children(node):
        result, (text, i) = node
        if not text:
            return
        for cut in (False, True):
            if not cut and i < len(text):
                yield result, (text, i + 1)
            if cut and legal(text[:i]):
                yield result + (text[:i],), (text[i:], 1)
    return children


def no_text(state):
    text, i = state
    return not text


# Take aa on the left. Segment the suffix aa.
def words_first_factored(text, words):
    root = ((), text)
    children = by_first_boundary(lambda word: word in words)
    yield from dfs(root, children, exhausted)


# Take aa on the right. Segment the prefix aa.
def words_last_factored(text, words):
    root = ((), text)
    children = by_last_boundary(lambda word: word in words)
    yield from dfs(root, children, exhausted)


# Skip gap 1. Test gap 2 with the same text.
def words_cut_factored(text, words):
    root = ((), (text, 1))
    children = by_boundary_membership(lambda word: word in words)
    yield from dfs(root, children, no_text)


# Transfer exercise. Keep the first-boundary partition and DFS verbatim.
# Replace just the test on a part. What problem does this solve now?
#
#     root = ((), "aab")
#     children = by_first_boundary(lambda part: part == part[::-1])
#     print(list(dfs(root, children, exhausted)))
#
# Predict both answers. Then switch to by_last_boundary. Is it enough
# to change this one line? Why does that version prepend its label?


# 6E. Does the general DFS still work on a tree only one edge deep?
# The state is the sum still owed. Each successful choice pays it all.
# Use positive n. A child has zero left and no children of its own.


# 15 — How many terms?
# Length 3 forces the start (15 - 3) / 3 = 4.
def by_length(node):
    result, n = node
    for k in range(1, n + 1):
        if k * (k + 1) // 2 > n:
            break
        a, remainder = divmod(n - k * (k - 1) // 2, k)
        if remainder == 0:
            yield tuple(range(a, a + k)), 0


# 15 — What is the first term?
# Start 4 forces 4, then 5, then 6. Stop at 15.
def by_start(node):
    result, n = node
    for a in range(1, n + 1):
        total = 0
        stop = a
        while total < n:
            total += stop
            stop += 1
        if total == n:
            yield tuple(range(a, stop)), 0


# Length 3 forces the start (15 - 3) / 3 = 4.
def consecutive_length_factored(n):
    root = ((), n)
    yield from dfs(root, by_length, exhausted)


# Start 4 forces 4, then 5, then 6. Stop at 15.
def consecutive_first_factored(n):
    root = ((), n)
    yield from dfs(root, by_start, exhausted)


# The rest is a classroom display and a check of the worked examples.
# Each comparison prints the functions themselves, including any edits.

EXAMPLES = [
    ("Permutations", (perm_first, perm_position), ("abc",),
     ("abc", "acb", "bac", "bca", "cab", "cba")),
    ("Subsequences", (sub_first, sub_contains), ("abc",),
     ("", "a", "ab", "abc", "ac", "b", "bc", "c")),
    ("Combination Sum", (sum_first, sum_contains, sum_multiplicity),
     ((2, 3, 5), 10), ((2, 2, 2, 2, 2), (2, 2, 3, 3), (2, 3, 5), (5, 5))),
    ("Word Break II", (words_first, words_last, words_cut),
     ("pineapplepenapple", {"pine", "apple", "pen", "applepen", "pineapple"}),
     (("pine", "apple", "pen", "apple"), ("pine", "applepen", "apple"),
      ("pineapple", "pen", "apple"))),
    ("Consecutive Numbers Sum", (consecutive_length, consecutive_first), (15,),
     ((15,), (7, 8), (4, 5, 6), (1, 2, 3, 4, 5))),
]


# Links for the side-by-side display and the equivalence tests.
FACTORED = {
    perm_first: (by_first_unused, perm_first_factored),
    perm_position: (by_position, perm_position_factored),
    sub_first: (by_first_selected, sub_first_factored),
    sub_contains: (by_membership, sub_contains_factored),
    sum_first: (by_first_coin, sum_first_factored),
    sum_contains: (by_coin_membership, sum_contains_factored),
    sum_multiplicity: (by_multiplicity, sum_multiplicity_factored),
    words_first: (by_first_boundary, words_first_factored),
    words_last: (by_last_boundary, words_last_factored),
    words_cut: (by_boundary_membership, words_cut_factored),
    consecutive_length: (by_length, consecutive_length_factored),
    consecutive_first: (by_start, consecutive_first_factored),
}


def compare(number, *variants, factored=False):
    from inspect import getcomments, getsource
    from itertools import zip_longest

    if not 1 <= number <= len(EXAMPLES):
        raise SystemExit("Pick a problem from 1 to 5.")
    title, functions, _, _ = EXAMPLES[number - 1]
    if any(i < 1 or i > len(functions) for i in variants):
        raise SystemExit(f"Choose variants from 1 to {len(functions)}.")
    if variants:
        functions = [functions[i - 1] for i in variants]
    # Keep the questions in view when projecting source in class.
    captions = [getcomments(f).splitlines() for f in functions]
    height = max(map(len, captions))
    if factored:
        print(getsource(dfs))
        columns = [(getsource(FACTORED[f][0]) + "\n" + getsource(FACTORED[f][1])).splitlines()
                   for f in functions]
    else:
        columns = [getsource(f).splitlines() for f in functions]
    # Align each loop even if one solution has an extra base case.
    loops = [next(i for i, line in enumerate(col) if line.lstrip().startswith("for "))
             for col in columns]
    for col, i in zip(columns, loops):
        col[i:i] = [""] * (max(loops) - i)
    if factored:
        # Start all the short DFS wrappers on the same row.
        height_code = max(map(len, columns))
        for col in columns:
            start = next(i for i, line in enumerate(col) if "_factored(" in line)
            col[start:start] = [""] * (height_code - len(col))
    for col, caption in zip(columns, captions):
        col[:0] = caption + [""] * (height + 1 - len(caption))
    widths = [max(map(len, col)) for col in columns]
    print(title, end="\n\n")
    for row in zip_longest(*columns, fillvalue=""):
        print("    ".join(line.ljust(w) for line, w in zip(row, widths)).rstrip())


def check():
    for title, functions, args, expected in EXAMPLES:
        print(title)
        for f in functions:
            answers = list(f(*args))
            # Refactoring should preserve the exact traversal order.
            _, factored = FACTORED[f]
            assert list(factored(*args)) == answers, f.__name__
            # Compare lists after sorting. Sets would hide duplicates.
            assert sorted(answers) == sorted(expected), f.__name__
            print(f"  {f.__name__:18}", answers)
        print()

    root = ((), "aab")
    for rule in (by_first_boundary, by_last_boundary):
        children = rule(lambda part: part == part[::-1])
        assert sorted(dfs(root, children, exhausted)) == [("a", "a", "b"), ("aa", "b")]

    assert len(list(words_first("aaaa", {"a", "aa"}))) == 5
    for n in range(1, 51):
        starts = list(consecutive_first(n))
        lengths = list(consecutive_length(n))
        assert starts == list(reversed(lengths))
        assert starts == list(consecutive_first_factored(n))
        assert lengths == list(consecutive_length_factored(n))

    for f in (perm_first, perm_position, sub_first, sub_contains):
        assert list(f("")) == [""]
    for f in (sum_first, sum_contains, sum_multiplicity):
        assert list(f((), 0)) == [()]
        assert list(f((2, 4), 3)) == []
    for f in (words_first, words_last, words_cut):
        assert list(f("", set())) == [()]
        assert list(f("catsandog", {"cat", "cats", "and", "sand", "dog"})) == []
        assert len(list(f("aaaa", {"a", "aa"}))) == 5


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 1:
        check()
    elif sys.argv[1] in ("compare", "factored") and len(sys.argv) >= 3:
        compare(*map(int, sys.argv[2:]), factored=sys.argv[1] == "factored")
    else:
        raise SystemExit("Usage: python3 partitioning_dfs.py [compare|factored PROBLEM [VARIANT ...]]")

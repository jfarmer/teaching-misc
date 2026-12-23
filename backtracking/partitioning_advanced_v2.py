"""Getting your hands on a tree: seven harder problems.

This file picks up where partitioning_dfs_v2.py leaves off. The method is the
same. Write down the answers to a small example, ask a question that sorts them
into groups, and describe each group with a pair: what remains, and the result
so far. The groups inside groups form a tree, and the code is a depth-first
search of it.

Each problem here has two or three trees that lead to very different code:

    1   Perfect matchings         Find a vertex's partner, or decide on an edge.
    2   Set partitions            Place a letter, finish a whole block, or decide
                                  whether two letters go together.
    3   One line of a nonogram    Fill cells, place runs, or hand out blanks.
    4   Balanced parentheses      Write the next symbol, or match the first open.
    5   Adding parentheses        Pick the last operation, pick the first, or
                                  read from left to right.
    6   Join trees                Split the tables in two, or attach one more.
    7   Topological orders        Pick the next job, or compare two jobs.

As before, each function has the question it asks, the rule for a node's
children, and a table of groups. Unless the question says otherwise, the table
shows the groups at the root.


RUNNING IT

    python3 partitioning_advanced_v2.py              # run the examples and checks
    python3 partitioning_advanced_v2.py compare 1    # section 1, side by side
    python3 partitioning_advanced_v2.py compare 7 2  # section 7, second only
"""

from itertools import combinations, product


# 1. PERFECT MATCHINGS
#
# Given some vertices and the edges allowed between them, list every way to pair
# up all the vertices. Each vertex is used exactly once. An edge is a pair of
# vertices, smaller one first.
#
# The examples use four vertices, A, B, C and D, with all six edges allowed:
#
#     AB CD
#     AC BD
#     AD BC
#
# "Which edge is first?" doesn't sort these into separate groups, because a
# matching has no first edge. AB CD would turn up under AB and again under CD.
# We need a question with one reply for each matching.


# A, B, C, D: Who is A's partner?
#
# Each node has one child for every vertex that the first
# remaining vertex can pair with.
#
#   Partner? | Group                      | Contents
#   ---------+----------------------------+---------
#   B          AB + each matching of C, D   AB CD
#   C          AC + each matching of B, D   AC BD
#   D          AD + each matching of B, C   AD BC
def match_partner(vertices, edges, result=frozenset()):
    if not vertices:
        yield result
        return

    first = min(vertices)
    for partner in sorted(vertices - {first}):
        if (first, partner) in edges:
            rest = vertices - {first, partner}
            yield from match_partner(rest, edges, result | {(first, partner)})


# A, B, C, D: Is the edge AB present?
#
# Each node has two children, no and yes, until no vertices
# remain or no edge fits the ones that do.
#
#   Present? | Group                                  | Contents
#   ---------+----------------------------------------+-------------
#   no         each matching of A, B, C, D without AB   AD BC, AC BD
#   yes        AB + each matching of C, D               AB CD
def match_edge(vertices, edges, result=frozenset()):
    if not vertices:
        yield result
        return

    usable = [edge for edge in edges if vertices.issuperset(edge)]
    if not usable:
        return

    first = min(usable)
    rest = edges - {first}

    # Exclude the first edge
    yield from match_edge(vertices, rest, result)

    # Include the first edge, which uses up both of its vertices
    yield from match_edge(vertices - set(first), rest, result | {first})


# In match_partner the edges are the same at every node, so what remains is just
# the vertices. In match_edge, saying no to AB uses up the edge but neither
# vertex. What remains has two parts: the vertices and the edges.
#
# The two trees are related in the same way as sub_first and sub_contains. Follow
# match_edge through no, no, yes: not AB, not AC, but AD. In match_partner that
# whole path is one step, from the root to its child D.
#
# Let the vertices be the squares of a board, with an edge between squares that
# touch. What does a perfect matching look like on the board?


# 2. SET PARTITIONS
#
# List every way to split some distinct letters into blocks. Neither the order of
# the blocks nor the order inside a block matters. For abc:
#
#     abc  ab|c  ac|b  a|bc  a|b|c


# abc, after placing a: Which block does b go in?
#
# Each node has one child for every block so far, and one
# more for a new block.
#
#   Block? | Group             | Contents
#   -------+-------------------+------------------
#   a's      ab, then place c    abc, ab|c
#   new      a|b, then place c   ac|b, a|bc, a|b|c
def partition_letter(letters, result=()):
    if not letters:
        yield result
        return

    first, rest = letters[0], letters[1:]

    # Add the first letter to a block we already have
    for i, block in enumerate(result):
        bigger = result[:i] + (block + first,) + result[i + 1:]
        yield from partition_letter(rest, bigger)

    # Start a new block with the first letter
    yield from partition_letter(rest, result + (first,))


# abc: Who is in a's block?
#
# Each node has one child for every set of letters that could
# join the first remaining letter, including none.
#
#   With a? | Group                    | Contents
#   --------+--------------------------+------------
#   nobody    a + each partition of bc   a|b|c, a|bc
#   b         ab + each partition of c   ab|c
#   c         ac + each partition of b   ac|b
#   b, c      abc                        abc
def partition_block(letters, result=()):
    if not letters:
        yield result
        return

    first, rest = letters[0], letters[1:]
    for size in range(len(rest) + 1):
        for others in combinations(rest, size):
            block = first + "".join(others)
            unused = "".join(letter for letter in rest if letter not in others)
            yield from partition_block(unused, result + (block,))


def are_apart(block1, block2, apart):
    return any(frozenset((x, y)) in apart for x in block1 for y in block2)


# abc: Are a and b together?
#
# Each node has two children, no and yes, until every two
# blocks are known to be apart.
#
#   Together? | Group                                     | Contents
#   ----------+-------------------------------------------+------------------
#   no          each partition of a, b, c with a, b apart   a|b|c, a|bc, ac|b
#   yes         each partition of ab, c                     ab|c, abc
def partition_pair(blocks, apart=frozenset()):
    unsettled = [(i, j) for i, j in combinations(range(len(blocks)), 2)
                 if not are_apart(blocks[i], blocks[j], apart)]
    if not unsettled:
        yield tuple(blocks)
        return

    i, j = unsettled[0]
    first, second = blocks[i], blocks[j]

    # Keep the two blocks apart
    yield from partition_pair(blocks, apart | {frozenset((first[0], second[0]))})

    # Merge the two blocks into one
    merged = blocks[:i] + (first + second,) + blocks[i + 1:j] + blocks[j + 1:]
    yield from partition_pair(merged, apart)


# The three functions settle different things at each step:
#
#   - partition_letter settles one letter. Its blocks can keep growing until the
#     last letter is placed, so a node has more children the more blocks it has.
#   - partition_block settles one block. A block never changes once it is in
#     result, and its letters never come up again.
#   - partition_pair settles one fact: whether two blocks belong together. It
#     starts with every letter in its own block.
#
# Suppose the letters were numbers, and every block had to have the same sum.
# Which function could give up on a bad partition earliest?


# 3. ONE LINE OF A NONOGRAM
#
# In a nonogram, the clue for a line gives the lengths of its runs of filled
# cells, in order. Runs have at least one blank between them. Given the number of
# cells and one or more runs, list every way to fill in the line. For 6 cells and
# the clue 2 1:
#
#     ##.#..  ##..#.  ##...#  .##.#.  .##..#  ..##.#


# 6 cells, clue 2 1: Is the first cell filled?
#
# Each node has a blank child unless a run is unfinished, and
# a filled child if the current run needs another cell.
#
#   Filled? | Group                                | Contents
#   --------+--------------------------------------+-----------------------
#   no        . + each way to fit 2 1 in 5 cells     ..##.#, .##..#, .##.#.
#   yes       # + each way to finish the 2, then 1   ##...#, ##..#., ##.#..
def line_cell(cells, runs, started=False, result=""):
    if cells == 0:
        if sum(runs) == 0:
            yield result
        return

    # Leave the cell blank, unless a run has started and isn't finished
    if not started or runs[0] == 0:
        rest = runs[1:] if started else runs
        yield from line_cell(cells - 1, rest, False, result + ".")

    # Fill the cell, if the current run needs another one
    if runs and runs[0] > 0:
        rest = (runs[0] - 1,) + runs[1:]
        yield from line_cell(cells - 1, rest, True, result + "#")


# 6 cells, clue 2 1: Where does the first run start?
#
# Each node has one child for every start that leaves room
# for the rest of the runs.
#
#   Start? | Group                               | Contents
#   -------+-------------------------------------+-----------------------
#   0        ##. + each way to fit 1 in 3 cells    ##.#.., ##..#., ##...#
#   1        .##. + each way to fit 1 in 2 cells   .##.#., .##..#
#   2        ..##. + each way to fit 1 in 1 cell   ..##.#
def line_run(cells, runs, result=""):
    if not runs:
        yield result + "." * cells
        return

    first, rest = runs[0], runs[1:]
    needed = sum(runs) + len(rest)
    for start in range(cells - needed + 1):
        piece = "." * start + "#" * first + ("." if rest else "")
        yield from line_run(cells - len(piece), rest, result + piece)


# The runs and the blanks between them need 4 of the 6 cells, as in ##.#. That
# leaves 2 spare blanks. A line has a gap before the first run, a gap after each
# run, and nothing else to decide: every answer is ##.# with the 2 spare blanks
# added to its gaps.


def draw(runs, gaps):
    return "." * gaps[0] + "".join("#" * run + "." * gap
                                   for run, gap in zip(runs, gaps[1:]))


# ##.# and 2 spare blanks: Which gap gets the first one?
#
# Each node has one child for every gap, starting from the
# last gap we used.
#
#   Gap?    | Group                                  | Contents
#   --------+----------------------------------------+-----------------------
#   before    .##.# + 1 spare blank in any gap         ..##.#, .##..#, .##.#.
#   between   ##..# + 1 spare blank between or after   ##...#, ##..#.
#   after     ##.#. + 1 spare blank after              ##.#..
def line_gap(spare, runs, gap=0, result=None):
    if result is None:
        result = (0,) + (1,) * (len(runs) - 1) + (0,)

    if spare == 0:
        yield draw(runs, result)
        return

    for i in range(gap, len(result)):
        wider = result[:i] + (result[i] + 1,) + result[i + 1:]
        yield from line_gap(spare - 1, runs, i, wider)


# line_cell has to remember the most. What remains is the number of cells, the
# runs, and whether a run has started. It also has dead ends: it can leave so
# many cells blank that the runs no longer fit.
#
# line_run never reaches a dead end, because needed leaves room for the runs that
# are still to come. One step of line_run is several steps of line_cell.
#
# line_gap never looks at the cells. Its loop is the one from Combination Sum:
# the spare blanks are all alike, so starting at gap instead of 0 keeps us from
# listing the same line twice.
#
# Suppose some cells were already filled in or marked blank. Which function is
# the easiest to change?


# 4. BALANCED PARENTHESES
#
# List every balanced string with a given number of pairs. For three pairs:
#
#     ((()))  (()())  (())()  ()(())  ()()()


# Three pairs, after writing (: Which symbol is next?
#
# Each node has an open child if any opens remain, and a
# close child if more closes remain than opens.
#
#   Next? | Group                                   | Contents
#   ------+-----------------------------------------+-----------------------
#   (       (( + each ending with 1 open, 3 closes    ((())), (()()), (())()
#   )       () + each ending with 2 opens, 2 closes   ()(()), ()()()
def brackets_next(opens, closes, result=""):
    if closes == 0:
        yield result
        return

    # Write an open
    if opens > 0:
        yield from brackets_next(opens - 1, closes, result + "(")

    # Write a close
    if closes > opens:
        yield from brackets_next(opens, closes - 1, result + ")")


# Every balanced string starts with an open, so at the root the question "Which
# symbol is next?" puts all the answers in one group. A different question splits
# them right away. The first open has a matching close somewhere, so every
# balanced string looks like
#
#     (X)Y
#
# where X and Y are balanced strings themselves, possibly empty. Choosing where
# the close goes decides how many pairs go in X and how many go in Y.
#
# That leaves two smaller problems, and an answer needs both of them solved. So
# what remains is a list of sizes to write in order, with a close between each
# size and the next. For example, (1, 1) means
#
#     a balanced string of 1 pair, then ")", then a balanced string of 1 pair


# Three pairs: Which close matches the first open?
#
# Each node has one child for every number of pairs that can
# go inside. If there are no pairs to write before the next
# close, its only child writes that close.
#
#   Inside? | Group                          | Contents
#   --------+--------------------------------+---------------
#   0 pairs   (X)Y with 0 pairs in X, 2 in Y   ()()(), ()(())
#   1 pair    (X)Y with 1 pair in X, 1 in Y    (())()
#   2 pairs   (X)Y with 2 pairs in X, 0 in Y   (()()), ((()))
def brackets_match(sizes, result=""):
    if sizes == (0,):
        yield result
        return

    first, rest = sizes[0], sizes[1:]

    # Nothing to write before the next close, so write the close
    if first == 0:
        yield from brackets_match(rest, result + ")")
        return

    for inside in range(first):
        after = first - inside - 1
        yield from brackets_match((inside, after) + rest, result + "(")


# Here is the path from the root to (()()):
#
#     sizes        result
#     (3,)
#     (2, 0)       (
#     (0, 1, 0)    ((
#     (1, 0)       (()
#     (0, 0, 0)    (()(
#     (0, 0)       (()()
#     (0,)         (()())
#
# X and Y are not two children of a node. Children are alternatives: each answer
# is in exactly one of them. X and Y are both part of every answer in the group,
# so they belong together in what remains.


# 5. DIFFERENT WAYS TO ADD PARENTHESES
#
# Given an expression, list every way to add parentheses so that the order of the
# operations is settled. For 2*3-4*5:
#
#     (2*(3-(4*5)))  (2*((3-4)*5))  ((2*3)-(4*5))  ((2*(3-4))*5)  (((2*3)-4)*5)
#
# An expression is a tuple of tokens, such as ("2", "*", "3"). The operators are
# at positions 1, 3, 5 and so on. The tables leave out the outermost parentheses.


# 2*3-4*5: Which operation is last?
#
# Each node has one child for every operator. Each child is
# two smaller problems, one on each side of the operator.
#
#   Last?    | Group                                   | Contents
#   ---------+-----------------------------------------+-------------------------
#   first *    2 * each way to do 3-4*5                  2*(3-(4*5)), 2*((3-4)*5)
#   -          each way to do 2*3 - each way to do 4*5   (2*3)-(4*5)
#   second *   each way to do 2*3-4 * 5                  (2*(3-4))*5, ((2*3)-4)*5
def ways_last(tokens):
    if len(tokens) == 1:
        yield tokens[0]
        return

    for i in range(1, len(tokens), 2):
        for left in ways_last(tokens[:i]):
            for right in ways_last(tokens[i + 1:]):
                yield f"({left}{tokens[i]}{right})"


# This is the first function that doesn't pass a partial answer down the tree.
# Choosing the last operation leaves two smaller problems, as in brackets_match.
# There we put both into what remains and solved them one after the other. Here we
# solve each one separately and combine their answers: every answer for the left
# goes with every answer for the right. The answers are built on the way back up.


# 2*3-4*5: Which operation is first?
#
# Each node has one child for every operator, except those to
# the left that don't use the piece we just built.
#
#   First?   | Group                            | Contents
#   ---------+----------------------------------+-------------------------
#   first *    each way to do (2*3)-4*5           ((2*3)-4)*5, (2*3)-(4*5)
#   -          each way to do 2*(3-4)*5           (2*(3-4))*5, 2*((3-4)*5)
#   second *   each way to do 2*3-(4*5), - next   2*(3-(4*5))
def ways_first(tokens, start=1):
    if len(tokens) == 1:
        yield tokens[0]
        return

    for i in range(start, len(tokens), 2):
        piece = f"({tokens[i - 1]}{tokens[i]}{tokens[i + 1]})"
        rest = tokens[:i - 1] + (piece,) + tokens[i + 2:]
        yield from ways_first(rest, max(1, i - 2))


# Without start, ways_first would list (2*3)-(4*5) twice: once doing 2*3 and then
# 4*5, and once doing 4*5 and then 2*3. The two multiplications don't affect each
# other, so either can go first. We keep the version that goes from left to
# right. After building a piece, the next operation can't be further left unless
# it uses that piece.


# 2*3-4*5, after reading 2*3: Read more, or combine?
#
# Each node has a read child if any tokens remain, and a
# combine child if there are two pieces to combine.
#
#   Next?   | Group                           | Contents
#   --------+---------------------------------+--------------------------------------
#   read      pieces 2*3-4, then *5 to read     2*(3-(4*5)), 2*((3-4)*5), (2*(3-4))*5
#   combine   pieces (2*3), then -4*5 to read   (2*3)-(4*5), ((2*3)-4)*5
def ways_next(tokens, pieces=()):
    if not pieces:
        tokens, pieces = tokens[1:], tokens[:1]

    if not tokens and len(pieces) == 1:
        yield pieces[0]
        return

    # Read the next operator and number
    if tokens:
        yield from ways_next(tokens[2:], pieces + tokens[:2])

    # Combine the last two pieces
    if len(pieces) > 1:
        left, operator, right = pieces[-3:]
        combined = f"({left}{operator}{right})"
        yield from ways_next(tokens, pieces[:-3] + (combined,))


# ways_next reads the expression once, from left to right, and only ever combines
# the two pieces at the end of pieces. In other words, pieces is a stack.
#
# ways_next and brackets_next have nearly the same tree. Where brackets_next
# writes an open, ways_next reads a number. Where brackets_next writes a close,
# ways_next combines two pieces. That is why 3 operators and 3 pairs of brackets
# both have 5 answers.


# 6. JOIN TREES
#
# A database joins tables two at a time. To join A, B and C, it can join any two
# of them first and then join the third to the result. List every way to join
# some tables. Joining A to B is the same as joining B to A. For A, B and C:
#
#     (AB)C  (AC)B  A(BC)
#
# The same trees describe how a set of species could be related, or how a
# single-elimination tournament could be set up.
#
# Here the answers are trees themselves. A tree is either a table, such as "A",
# or a pair of trees, such as (("A", "B"), "C"). We always write the side that
# has the earliest table first.


# A, B, C, D: What does the last join put together?
#
# Each node has one child for every way to split the tables in
# two. Each child is two smaller problems, one for each side.
#
#   Last join? | Group                        | Contents
#   -----------+------------------------------+-----------------------------
#   A, BCD       A with each tree for B, C, D   A(B(CD)), A((BC)D), A((BD)C)
#   AB, CD       AB with CD                     (AB)(CD)
#   AC, BD       AC with BD                     (AC)(BD)
#   AD, BC       AD with BC                     (AD)(BC)
#   ABC, D       each tree for A, B, C with D   (A(BC))D, ((AB)C)D, ((AC)B)D
#   ABD, C       each tree for A, B, D with C   (A(BD))C, ((AB)D)C, ((AD)B)C
#   ACD, B       each tree for A, C, D with B   (A(CD))B, ((AC)D)B, ((AD)C)B
def join_top(tables):
    if len(tables) == 1:
        yield tables[0]
        return

    first, rest = tables[0], tables[1:]
    for size in range(len(rest)):
        for others in combinations(rest, size):
            unused = tuple(table for table in rest if table not in others)
            for left in join_top((first,) + others):
                for right in join_top(unused):
                    yield (left, right)


# Take D out of any tree for A, B, C and D, and what's left is a tree for A, B
# and C. So we can ask where D was. It was joined either to a single table or to
# the result of an earlier join.


def attach(tree, table):
    # Join the table to this whole tree
    yield (tree, table)

    # Or attach it somewhere inside the left side or the right side
    if isinstance(tree, tuple):
        left, right = tree
        for new_left in attach(left, table):
            yield (new_left, right)
        for new_right in attach(right, table):
            yield (left, new_right)


# A, B, C joined as (AB)C: Where does D attach?
#
# Each node has one child for every place in the tree so far:
# every table, and the result of every join.
#
#   Attach to? | Group                      | Contents
#   -----------+----------------------------+---------
#   (AB)C        D joined to the whole tree   ((AB)C)D
#   AB           D joined to AB               ((AB)D)C
#   A            D joined to A                ((AD)B)C
#   B            D joined to B                (A(BD))C
#   C            D joined to C                (AB)(CD)
def join_next(tables, result=None):
    if result is None:
        tables, result = tables[1:], tables[0]

    if not tables:
        yield result
        return

    first, rest = tables[0], tables[1:]
    for tree in attach(result, first):
        yield from join_next(rest, tree)


# There are two kinds of tree here: the tree we search, and the trees that are
# its nodes. attach is a depth-first search of one node, and it yields that
# node's children.
#
# join_next also makes the answers easy to count. A tree with 1 table has 1 place
# to attach another, a tree with 2 has 3 places, and a tree with 3 has 5. So 4
# tables have 1 * 3 * 5 = 15 join trees.
#
# We could also ask "Which two tables are joined first?" Which join trees for A,
# B, C and D would that list twice?


# 7. TOPOLOGICAL ORDERS
#
# Given some jobs and a set of pairs (a, b) meaning "a runs before b", list every
# order that respects all the pairs. Assume the pairs contain no cycles.
#
# The examples use jobs A, B and C, where A runs before C:
#
#     ABC  ACB  BAC


# A before C: Which job is first?
#
# Each node has one child for every remaining job that
# doesn't have to wait for another remaining job.
#
#   First? | Group                                  | Contents
#   -------+----------------------------------------+---------
#   A        A + each order of B, C                   ABC, ACB
#   B        B + each order of A, C with A before C   BAC
def order_first(jobs, before, result=""):
    if not jobs:
        yield result
        return

    for job in sorted(jobs):
        if not any((other, job) in before for other in jobs):
            rest = jobs - {job}
            yield from order_first(rest, before, result + job)


# An order also settles, for every two jobs, which one runs earlier. So we can
# ask about two jobs at a time. Once every pair of jobs is settled, there is only
# one order left.
#
# Settling one pair can settle others. If A runs before C and C runs before B,
# then A runs before B. add_implied adds every pair that follows this way.


def add_implied(jobs, before):
    before = set(before)
    for middle in jobs:
        earlier = [a for a, b in before if b == middle]
        later = [b for a, b in before if a == middle]
        before.update((a, b) for a in earlier for b in later)
    return frozenset(before)


def in_order(jobs, before):
    # The first job has 0 jobs before it, the second has 1, and so on.
    return "".join(sorted(jobs, key=lambda job: sum(b == job for a, b in before)))


# A before C: Which of B and C runs earlier?
#
# Each node has two children, one for each way to settle an
# unsettled pair, until every pair is settled.
#
#   Earlier? | Group                                  | Contents
#   ---------+----------------------------------------+---------
#   B          each order with A before C, B before C   ABC, BAC
#   C          each order with A before C, C before B   ACB
def order_pair(jobs, before):
    before = add_implied(jobs, before)
    unsettled = [(a, b) for a, b in combinations(sorted(jobs), 2)
                 if (a, b) not in before and (b, a) not in before]
    if not unsettled:
        yield in_order(jobs, before)
        return

    a, b = max(unsettled)

    # a runs before b
    yield from order_pair(jobs, before | {(a, b)})

    # b runs before a
    yield from order_pair(jobs, before | {(b, a)})


# Here are the two trees. order_first groups ABC with ACB, which start with the
# same job. order_pair groups ABC with BAC, which agree about B and C.
#
#     all three
#     ├── A is first
#     │   ├── B is second               ABC
#     │   └── C is second               ACB
#     └── B is first                    BAC
#
#     all three
#     ├── B runs before C
#     │   ├── A runs before B           ABC
#     │   └── B runs before A           BAC
#     └── C runs before B               ACB
#
# In order_pair the result so far is before, the set of pairs settled up to now.
# What remains is the list of unsettled pairs, which we can work out from before.
# No job has a place in the order until every pair is settled.


VERTICES = frozenset("ABCD")
EDGES = frozenset(combinations("ABCD", 2))
JOBS = frozenset("ABC")
BEFORE = frozenset({("A", "C")})

# Each function is listed with its own arguments, because two functions for the
# same problem can describe the root differently.
EXAMPLES = [
    ("Perfect Matchings",
     ((match_partner, (VERTICES, EDGES)), (match_edge, (VERTICES, EDGES))),
     {frozenset({("A", "B"), ("C", "D")}),
      frozenset({("A", "C"), ("B", "D")}),
      frozenset({("A", "D"), ("B", "C")})}),
    ("Set Partitions",
     ((partition_letter, ("abc",)), (partition_block, ("abc",)),
      (partition_pair, (("a", "b", "c"),))),
     {("abc",), ("ab", "c"), ("ac", "b"), ("a", "bc"), ("a", "b", "c")}),
    ("One Line of a Nonogram",
     ((line_cell, (6, (2, 1))), (line_run, (6, (2, 1))), (line_gap, (2, (2, 1)))),
     {"##.#..", "##..#.", "##...#", ".##.#.", ".##..#", "..##.#"}),
    ("Balanced Parentheses",
     ((brackets_next, (3, 3)), (brackets_match, ((3,),))),
     {"((()))", "(()())", "(())()", "()(())", "()()()"}),
    ("Different Ways to Add Parentheses",
     ((ways_last, (tuple("2*3-4*5"),)), (ways_first, (tuple("2*3-4*5"),)),
      (ways_next, (tuple("2*3-4*5"),))),
     {"(2*(3-(4*5)))", "(2*((3-4)*5))", "((2*3)-(4*5))", "((2*(3-4))*5)",
      "(((2*3)-4)*5)"}),
    ("Join Trees",
     ((join_top, (("A", "B", "C"),)), (join_next, (("A", "B", "C"),))),
     {(("A", "B"), "C"), (("A", "C"), "B"), ("A", ("B", "C"))}),
    ("Topological Orders",
     ((order_first, (JOBS, BEFORE)), (order_pair, (JOBS, BEFORE))),
     {"ABC", "ACB", "BAC"}),
]


def compare(number, *variants):
    from inspect import getcomments, getsource
    from itertools import zip_longest

    if not 1 <= number <= len(EXAMPLES):
        raise SystemExit(f"Pick a section from 1 to {len(EXAMPLES)}.")
    title, examples, _ = EXAMPLES[number - 1]
    functions = [f for f, _ in examples]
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


def distinct(answers):
    answers = list(answers)
    assert len(answers) == len(set(answers)), "an answer was repeated"
    return set(answers)


def check():
    for title, examples, expected in EXAMPLES:
        print(title)
        for f, args in examples:
            answers = list(f(*args))
            assert distinct(answers) == expected, f.__name__
            print(f"  {f.__name__:18}", answers)
        print()

    for n, count in enumerate((1, 0, 1, 0, 3, 0, 15)):
        graph = frozenset(range(n)), frozenset(combinations(range(n), 2))
        matchings = distinct(match_partner(*graph))
        assert matchings == distinct(match_edge(*graph)) and len(matchings) == count

    for n, count in enumerate((1, 1, 2, 5, 15, 52, 203)):
        letters = "abcdef"[:n]
        partitions = distinct(partition_letter(letters))
        assert partitions == distinct(partition_block(letters))
        assert partitions == distinct(partition_pair(tuple(letters)))
        assert len(partitions) == count

    # Compare with every possible line, keeping the ones that match the clue.
    for cells in range(1, 10):
        for runs in ((1,), (3,), (2, 1), (1, 1, 1), (1, 3, 2)):
            lines = {line for line in map("".join, product(".#", repeat=cells))
                     if tuple(map(len, line.replace(".", " ").split())) == runs}
            assert distinct(line_cell(cells, runs)) == lines
            assert distinct(line_run(cells, runs)) == lines
            spare = cells - sum(runs) - (len(runs) - 1)
            if spare >= 0:
                assert distinct(line_gap(spare, runs)) == lines

    for n, count in enumerate((1, 1, 2, 5, 14, 42, 132)):
        strings = distinct(brackets_next(n, n))
        assert strings == distinct(brackets_match((n,))) and len(strings) == count
        tokens = tuple("+".join("abcdefg"[:n + 1]))
        ways = distinct(ways_last(tokens))
        assert ways == distinct(ways_first(tokens)) == distinct(ways_next(tokens))
        assert len(ways) == count

    for n, count in enumerate((1, 1, 3, 15, 105, 945), 1):
        tables = tuple("ABCDEF"[:n])
        trees = distinct(join_top(tables))
        assert trees == distinct(join_next(tables)) and len(trees) == count

    jobs = frozenset("ABCD")
    orders = distinct(order_first(jobs, BEFORE))
    assert orders == distinct(order_pair(jobs, BEFORE)) and len(orders) == 12


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 1:
        check()
    elif sys.argv[1] == "compare" and len(sys.argv) >= 3:
        compare(*map(int, sys.argv[2:]))
    else:
        raise SystemExit("Usage: python3 partitioning_advanced_v2.py "
                         "[compare SECTION [FUNCTION ...]]")

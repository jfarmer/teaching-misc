# The Gospel of Tree, by example.
#
# Every backtracking problem is a DFS of some tree. These four problems
# are ordered so the tree gets a little richer each time. In all of them:
#
#   one function call  = one node
#   each recursive call = one child edge
#   the base case       = a leaf
#
# Draw the tree, then read the code. The recursive calls ARE the edges.


# 1. Binary strings of length n -- the pure binary tree.
#
#    Node:     a partial string
#    Children: append "0", append "1"   (always exactly 2)
#    Leaf:     a string of length n
#
# Fixed branching factor, fixed depth. The simplest tree there is.
def binary_strings(n):
    def dfs(prefix):
        if len(prefix) == n:        # leaf
            print(prefix)
            return

        dfs(prefix + "0")           # left child
        dfs(prefix + "1")           # right child

    dfs("")


# 2. Phone keypad letters -- the input IS the tree.
#
#    Node:     a partial string, one tree level per digit
#    Children: the letters mapped to the next digit
#    Leaf:     a string as long as `digits`
#
# Branching varies by level: "2" has 3 children, "7" has 4. You don't
# invent the tree -- the input hands it to you.
KEYS = {
    "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
    "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
}

def letter_combos(digits):
    def dfs(index, prefix):
        if index == len(digits):            # leaf
            print(prefix)
            return

        for letter in KEYS[digits[index]]:  # one child per letter
            dfs(index + 1, prefix + letter)

    dfs(0, "")


# 3. Combinations -- choose k numbers from 1..n.
#
#    Node:     a partial combination
#    Children: every number larger than the last one picked
#    Leaf:     a combination of size k
#
# `start` is the whole trick: it tells a node which children it may have.
# Branching shrinks as you move deeper and rightward.
def combinations(n, k):
    def dfs(start, combo):
        if len(combo) == k:                  # leaf
            print(combo)
            return

        for next_num in range(start, n + 1): # children: larger numbers
            dfs(next_num + 1, combo + [next_num])

    dfs(1, [])


# 4. Balanced parentheses -- the binary tree of #1, pruned by reject().
#
#    Node:     a partial string + counts of open/close used
#    Children: add "(" (if opens remain), add ")" (if it stays balanced)
#    Leaf:     a string of length 2n
#
# Same two-child shape as binary_strings, but each `if` is a reject()
# check guarding a child edge. (See brackets.py for a standalone version.)
def balanced_parens(n):
    def dfs(prefix, open_count, close_count):
        if len(prefix) == 2 * n:                 # leaf
            print(prefix)
            return

        if open_count < n:                       # left child -- legal?
            dfs(prefix + "(", open_count + 1, close_count)

        if close_count < open_count:             # right child -- legal?
            dfs(prefix + ")", open_count, close_count + 1)

    dfs("", 0, 0)


if __name__ == "__main__":
    print("--- binary_strings(3) ---")
    binary_strings(3)

    print("--- letter_combos('23') ---")
    letter_combos("23")

    print("--- combinations(4, 2) ---")
    combinations(4, 2)

    print("--- balanced_parens(3) ---")
    balanced_parens(3)

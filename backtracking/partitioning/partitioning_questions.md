# A repertoire of partitioning questions

Pick the table that matches the shape of one completed answer. Try two questions before choosing a traversal. The examples include prompts worth rejecting. Ask what remains, how to reconstruct the answer and what gets smaller.

## Collections and multisets

| Ask about the answer | Try it on |
|---|---|
| Does it contain a distinguished element? | Subsets, combinations, independent sets, House Robber, vertex covers |
| How many copies of x occur? | Combination Sum I and II, multiset subsets, coin change, integer partitions |
| How many elements are there? | Subsequences, integer partitions, fixed-size matchings |
| What is its minimum? | Combinations, sorted coin combinations, independent sets with ordered vertices |
| How many elements lie in the left half of the input? | Combinations, subset sum, balanced teams |

## Sequences and permutations

| Ask about the answer | Try it on |
|---|---|
| What comes first, including the possibility of stopping? | Permutations, subsequences, combinations, topological orderings, House Robber |
| What comes last? | Permutations, topological orderings, increasing subsequences |
| Where does a particular element occur? | Insertion permutations, position of the first double step in Climbing Stairs |
| How long is it? | Consecutive Numbers Sum, Climbing Stairs, subsequences, permutations |
| Does x precede y? | Linear extensions, schedules with precedence constraints |
| Which elements occupy the first k positions? | Topological orderings, permutations, team assignments |

## Segmentations

| Ask about the answer | Try it on |
|---|---|
| Where is the first boundary? | Word Break I and II, Palindrome Partitioning I and II, Restore IP Addresses, Decode Ways, Extra Characters |
| Where is the last boundary? | The same problems read from the right, document line breaking |
| Is there a cut at gap i? | Compositions, unconstrained string splitting, word segmentation |
| How many parts does it have? | Compositions, exact-k segmentation, minimum palindrome cuts |
| Which segment covers position i? | Dictionary segmentation, interval coverings, tilings of a strip |

## Set partitions

| Ask about the answer | Try it on |
|---|---|
| Who shares the first element's block? | Set partitions, unlabeled teams, grouping tasks |
| How large is that block? | Equal-sized teams, counting set partitions |
| Are x and y together? | Clustering, graph coloring up to color renaming |
| Is x alone? | Set partitions, arrangements of singles and pairs |
| How many blocks are there? | Stirling numbers of the second kind, grouping into nonempty bins |

## Matchings and coverings

| Ask about the answer | Try it on |
|---|---|
| Who is paired with x? | Perfect matchings, domino tilings, tournament pairings, balanced parentheses |
| Is x paired at all? | General matchings, arrangements of singles and pairs |
| Is a particular pair used? | Matchings, domino tilings, matching with forbidden pairs |
| Which piece covers a fixed cell? | Exact cover, polyomino tilings, domino tilings |
| Where does the first pair close? | Noncrossing matchings, balanced parentheses |

## Assignments and boards

| Ask about the answer | Try it on |
|---|---|
| What value occupies a fixed location? | Sudoku, graph coloring, permutations, N-Queens by row |
| Where does a fixed value occur? | Sudoku within a row, N-Queens by column, insertion permutations |
| Which locations receive a given value? | Graph coloring, assigning tasks to workers |
| Do two locations receive equal values? | Graph coloring of nonadjacent vertices, grouping assignments |
| Is this square occupied? | N-Queens, nonattacking rooks, placing pieces with exclusions |

## Paths and graphs

| Ask about the answer | Try it on |
|---|---|
| Which vertex immediately precedes the destination? | Word Ladder II, shortest paths, Hamiltonian paths |
| Does it contain edge e? | Spanning trees, perfect matchings, paths in a DAG |
| Which edge crosses a cut first? | Paths between regions, grid paths |
| How many edges does it use? | Walks of bounded length, paths in a DAG |
| Which vertices are connected to v in the selected subgraph? | Connected components, spanning forests |

## Trees

| Ask about the answer | Try it on |
|---|---|
| Which element is the root? | Binary search trees, expression trees |
| Who is the parent of v? | Rooted spanning trees, organizational hierarchies |
| Is v a leaf? | Labeled trees, spanning trees with degree constraints |
| How large is the left subtree? | Ordered binary tree shapes, binary search trees |
| Which labels lie below a given child? | Labeled binary trees, recursive clustering |

## Processes and histories

| Ask about the answer | Try it on |
|---|---|
| What happened first? | Climbing Stairs, schedules, operation sequences |
| What happened last? | Burst Balloons, matrix-chain multiplication, topological orderings |
| How many times did a particular operation occur? | Climbing Stairs, coin change, edit scripts |
| When did an event first occur? | First double step, first return to the diagonal in a lattice path |
| What was the state halfway through? | Fixed-length walks, layered paths, planning with a fixed horizon |

## Two ways to reuse a question

**Reverse it.** For an assignment f, fix x and ask for f(x), or fix y and ask which inputs map to y. Compare a Sudoku cell's digit with the location of a digit in a row. The latter has a unique answer because the row has an exactly-once constraint.

**Change the distinguished object.** In a domino tiling any uncovered square works. Choose one with the fewest legal partners. Zero partners proves impossibility. One forces the move. Use a deterministic tie-break so the same completed tiling has a unique derivation.

For each proposal, try to find a vacuous question, a nontrivial split that needs a new parameter, and a split that closes immediately. Return to the [opening exercise](README.md) for an example of each.

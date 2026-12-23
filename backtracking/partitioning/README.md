# Where do we get the tree?

Imagine an oracle hands you a bag containing every correct answer exactly once. **What questions could you ask about an answer to sort the bag into buckets?** Pick a bucket. What can you remove from every answer in it? What problem remains? Can you put the removed piece back uniquely?

## Opening exercise

Write the permutations and subsequences of `abc` on the board. Include the empty subsequence. For the third row, write all ways to express 15 as a sum of consecutive **positive** integers, including 15 itself. Cover the answers below until the class has proposed its own.

| Output | Starts with what? | Contains a fixed element? | Length? |
|---|---|---|---|
| Permutations | | | |
| Subsequences | | | |
| Consecutive sums | | | |

Ask for a check whenever the answer leads directly to a smaller instance in the same family or lets us reconstruct a candidate cheaply. Have students defend the blanks too. If a question creates several buckets, can they generate the contents of one without first solving the original problem?

<details>
<summary>Instructor key and discussion</summary>

| Output | Starts with | Contains | Length |
|---|:---:|:---:|:---:|
| Permutations | ✓ | | |
| Subsequences | ✓ | ✓ | |
| Consecutive sums | ✓ | | ✓ |

Fix the input element a. All permutations contain it. Removing a fixed **first** letter, however, leaves a permutation of the others. In a subsequence, fixing the first selected element discards the prefix through it. Asking about membership of the first input element leaves the same suffix in both branches.

Length has three different effects.

1. Every permutation has length three.
2. The length buckets of the subsequences have sizes 1, 3, 3, 1. No unrestricted subsequence problem on distinct symbols has three answers. If students already have a combinations generator, let them argue for a check here. They have changed the available subproblems.
3. The consecutive sums are 15, 7+8, 4+5+6 and 1+2+3+4+5. What happened to length four? For length k, the first term must be
   $a=(15-k(k-1)/2)/k$. At k = 4 this gives 9/4. For any target n, stop once $k(k+1)/2>n$. There is at most one candidate per bucket. Fixing the start works too, since adding successive positive terms increases the sum strictly. It generally takes more starts to check than lengths.

A blank means we have no immediate decomposition from that question under these conventions. Invite students to overturn one by providing a reconstruction rule.

</details>

## Running the class

Use Python 3.10 or newer with the standard library. Run from this directory with assertions enabled. Each lesson is self-contained. Read the comments in source order, pause at an exercise, and run the file to check the examples.

```sh
python3 01_partitioning.py
python3 02_backtracking.py
python3 03_state_graphs.py
python3 04_dynamic_programming.py
```

| Suggested hour | Lesson and stopping point | Exercise |
|---|---|---|
| 0–15 min | [Discover the partition](01_partitioning.py), 1A–1D | Fill the board, then derive insertion permutations by reversing the question. |
| 15–30 min | [Traverse the tree](02_backtracking.py), 2A–2B | Reuse one constructor for three problems. Which constraints can reject a prefix? |
| 30–45 min | [Forget the history](03_state_graphs.py), 3A–3C | Try to merge ab and ba when two adjacent vowels are forbidden. Repair the state. |
| 45–60 min | [Aggregate paths](04_dynamic_programming.py), 4A–4D and 4G | Use the same edges for existence, enumeration and counting. Inline Decode Ways. |

For a second session use 1E–1F for multiplicity, 2C–2E for permutations, matchings and mutable paths, 3D–3E for lattice paths and IPv4, and 4E–4F for optimization. The [question bank](partitioning_questions.md) is optional.

## Course matrix

A check gives one useful route into the problem. Rows include worked examples and transfer exercises. First means the first selected item in a canonical order, including the first word of a sentence. Position fixes an object and asks where it occurs. Boundary asks where a component ends. They can describe the same partition. For collections with repeated values, use indices or canonical multiplicities as appropriate.

| Problem | Starts with | Contains | Length | Position | Multiplicity | Boundary | Partner |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Permutations | ✓ | | | ✓ | | | |
| Subsequences / subsets | ✓ | ✓ | | | | | |
| Consecutive Numbers Sum | ✓ | | ✓ | | | | |
| Combinations | ✓ | ✓ | | | | | |
| Climbing Stairs | ✓ | | ✓ | ✓ | ✓ | | |
| Combination Sum I and II | ✓ | ✓ | | | ✓ | | |
| Integer partitions | ✓ | ✓ | ✓ | | ✓ | | |
| House Robber | ✓ | ✓ | | | | | |
| Independent sets | ✓ | ✓ | | | | | |
| Word Break I and II | ✓ | | | | | ✓ | |
| Palindrome Partitioning I and II | ✓ | | | | | ✓ | |
| Restore IP Addresses | ✓ | | | | | ✓ | |
| Decode Ways | ✓ | | | | | ✓ | |
| Extra Characters | ✓ | | | | | ✓ | |
| N-Queens | ✓ | ✓ | | ✓ | | | |
| Topological orderings | ✓ | | | | | | |
| Sudoku | | | | ✓ | | | |
| Perfect matchings | | ✓ | | | | | ✓ |
| Domino tilings | | ✓ | | | | | ✓ |
| Generate Parentheses | | | | ✓ | | ✓ | ✓ |
| Spanning trees | | ✓ | | | | | |

**Prompts for the less obvious cells.** For stairs of length k summing to n, exactly n−k steps are twos. For integer partitions into k positive parts, subtract one from each part and drop zeros to get a partition into at most k parts. Restore by padding with zeros and adding one. This uses an enlarged family, just as fixed-length subsequences do. For balanced parentheses locate the mate of the first opening symbol. It separates two independent balanced strings. For spanning trees fix an edge and delete or contract it, preserving parallel edge identities.

## From a partition to a graph

For a node representing a family S, a question q defines buckets by grouping outputs with the same answer. Disjointness and coverage follow from q being a function. The algorithmic work is finding smaller instances, a cheap way to generate the buckets and a reversible reconstruction rule. Recursion needs a decreasing measure. For a choice leading to two independent subproblems, such as the parentheses split, the bucket can be a Cartesian product. These lessons concentrate on decompositions that emit one label and leave one residual state.

In the tree a node occurrence has a history and a state. Label each edge by the contribution to the history. In the graph, keep only the state at each vertex. Compare the two pictures for the same input.

```mermaid
graph TD
    R["catsanddog"] -->|cat| A["sanddog"]
    R -->|cats| B["anddog"]
    A -->|sand| C["dog"]
    B -->|and| D["dog"]
    C -->|dog| E["done"]
    D -->|dog| F["done"]
```

```mermaid
graph TD
    R["0"] -->|cat| A["3"]
    R -->|cats| B["4"]
    A -->|sand| C["7"]
    B -->|and| C
    C -->|dog| D["10"]
```

At index 7 there are **two prefixes and one possible suffix**. A global visited set is fine for reachability. Using one to skip the second visit during enumeration loses a sentence. Caching the suffix count is safe because both incoming paths can use it. For IPv4, the prefixes `1.1` and `11` consume the same characters but leave different numbers of slots. Attach that count to the state.

### Instructor notes on the mathematics

- **Laminar families.** The successful derivations below two nodes are nested or disjoint. Treat emitting at an internal node as a separate terminal edge. If derivations correspond bijectively to outputs, this gives a hierarchy on the outputs after removing empty branches and suppressing unary nodes. If choosing a then b or b then a produces the same set, the images of sibling branches can overlap. Canonical ordering repairs that example.
- **Unfolding.** A vertex of the path tree is a path from the root, including the empty path. Each extension by one edge gives a child. Identifying occurrences by their endpoints recovers the reachable DAG when copies of each original edge are identified too. Retain distinct parallel edges. Counting paths counts derivations, which can exceed the number of distinct printed strings.
- **Acyclicity.** Retain self-loops when testing a quotient. A partition of a finite rooted tree gives an acyclic quotient exactly when its classes form a transverse partition of the ancestor poset. Equivalently, repeatedly remove a whole block of currently available sources. Every such removal order witnesses acyclicity. Conversely a topological order of the quotient gives precisely these removals. Antichains alone fail. On branches root → a → c and root → b → d, merging a with d and b with c creates a two-cycle.
- **Sufficiency.** Acyclicity says nothing about whether a merge preserves answers. For labeled path enumeration, check that equivalent nodes agree on acceptance and the multiset of outgoing (label, successor class) pairs. Induction from the sinks gives identical labeled continuation multisets. A scalar objective may require less. Transversality concerns blocks of tree vertices. It cannot tell us whether a question about completed outputs will be productive.

## Cost of the representation

For n characters let E count admissible edges, L be the longest dictionary word length capped at n, and K count completed paths. Costs exclude returned outputs and input storage. Count arithmetic assumes unit-cost integers. Python's arbitrary-precision counts may grow with n.

| Example | Time | Auxiliary space | Where it goes |
|---|---|---|---|
| Word Break with the supplied slicing predicate | O(n + nL²) expected | O(n) for reachability | Substring copies and hashing. A trie gives O(n + nL) character work after construction. |
| Word Break II with pruning | O(n + nL² + nK) expected | O(n + E + W) | W counts characters copied into retained labels. Store index pairs to avoid W. |
| Palindrome cuts | O(n + E) | O(n + E) | Center expansion emits each edge once. Direct relaxation in center order can reduce space to O(n). |
| Palindrome enumeration | O(n + E + nK) | O(n + E) | Every suffix admits a single-character continuation. |
| Decode Ways | O(n) | O(n), then O(1) words | Only the next two positions can receive contributions. |
| House Robber | O(n) | O(n) | The same rolling optimization applies. |

Explicit graphs share transitions. Implicit adjacency can skip unreachable states. An unpruned DFS can still take exponential time with zero outputs. Try the long string ending in b in lesson 4. The teaching implementations use recursion on small inputs. For long chains use iterative traversal or topological evaluation.

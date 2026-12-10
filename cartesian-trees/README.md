---
title: Cartesian Trees
permalink: /cartesian-trees/
---

# Cartesian Trees

- [Interactive Cartesian tree construction](insertion.html)
- [Cartesian tree exercises and worked solutions](https://github.com/jfarmer/teaching-misc/blob/main/cartesian-trees/monotonic_stack_cartesian.py)

Download [monotonic_stack_cartesian.py](monotonic_stack_cartesian.py) and run `python3 monotonic_stack_cartesian.py` to check the worked examples.

## Min-Heaps

A **min-heap** is a binary tree with the following property: the root of each subtree is smaller than all its descendants. Don't worry about duplicates for now.

Folks sometimes say "binary heap" to mean a min-heap where the tree is complete, i.e., every level except possibly the last is full and the nodes on the last level are as far left as possible. We don't care about that here.

Say we have the array `[30, 10, 50]`. How many different min-heaps can we make with those three numbers? Again, any shape is fair game so long as it satisfies the "min-heap property".

In *any* min-heap, the smallest value is going to be the root. So, `10` is the root. What choices do we have for `30` and `50`?

- If 10 has two children, we get two trees. Either 30 is on the left or 50 is.
- If 10 has one child, that child has to be 30 (otherwise `30` would be a descendant of `50`, violating the min-heap condition). Now we have two choices for where to put 30 and two choices for where to put 50.

That makes 6 trees:

```text
    10          10
   /  \        /  \
  30  50      50  30

      10        10        10          10
     /         /            \           \
    30        30            30          30
   /            \          /              \
  50            50        50              50
```

In general, if our array has `n` elements then there are `n!` min-heaps.

Now, say we want to traverse the tree in a way that reproduces the original data. Only an in-order traversal makes sense:

1. Make the minimum the root
2. (Recursively) construct an order-respecting min-heap out of everything to the minimum's left and right
3. Make those the left and right subtrees, respectively

Compare to a post-order DFS, for example. The last node you visit is the root, so the minimum would have to come last in the array.

So, for *some* data you can find a min-heap whose post-order traversal reproduces the original data, but there's *always* a min-heap whose in-order traversal does. In fact, that tree is unique. For any array there's exactly one min-heap whose in-order traversal reproduces the original data. That's the **Cartesian tree** for that array.

Look at the six trees above. Which one visits `[30, 10, 50]` in order? Remember, an in-order traversal visits the left subtree, then the root, then the right subtree. Only the first one does. That's the **Cartesian tree** for `[30, 10, 50]`.

What happens if we change the input to `[30, 50, 10]`? Which of the six do we get now?

## Constructing the Tree

How do we know there's exactly one such tree for *every* input?

1. The minimum has to be the root. That's true of any min-heap.
2. Say the minimum is at index `k` and the array has length `n`. We have to visit everything in `a[0:k]` before we visit `a[k]`. That's exactly what belongs in the left subtree. By the same reasoning, `a[k+1:n]` goes in the right subtree.

   You can think of writing the original array like:

   ```python
   n = len(array)
   array == array[0:k] + [array[k]] + array[k+1:n]
   ```

3. What tree do we put on the left? Well, we need a min-heap whose in-order traversal is `a[0:k]`. That's the Cartesian tree for `a[0:k]`. Same question, shorter array.

Written in Python, with `Node(value, left, right)` for a binary tree node and `None` for the empty tree, that's

```python
def cartesian_tree(a):
    if not a:
        return None

    k = a.index(min(a))

    return Node(
        a[k],
        left=cartesian_tree(a[:k]),
        right=cartesian_tree(a[k+1:])
    )
```

How long does this take if the input is already sorted? We scan `n` values to find the minimum, then `n-1` values to find the next minimum, and so on. That's `n + (n-1) + ... + 1`, or `O(n^2)` in the worst case. Even if we pass indices around to avoid copying slices, we still do all those scans.

We can build the same tree in `O(n)`. How?

## Adding One Value at a Time

If we're looking for an `O(n)` solution then we should think about scanning the original array one element at a time, adjusting the tree as we go. Let's look at two simple cases. What do the trees look like if the data is monotonically decreasing? Monotonically increasing?

```text
[90, 50, 10]          [10, 50, 90]

        10             10
       /                 \
      50                  50
     /                      \
    90                       90
```

Say the next value is 20. Where does it go in each tree?

- For `[90, 50, 10]`, we need to visit `[90, 50]`, then 10, then 20. That's easy. Make 20 the right child of 10.
- For `[10, 50, 90]`, what if we make 20 the right child of 90? We'd visit it last, like we want, but then 90 would have a child smaller than itself.
- So look at the right subtree of 10. Its values are now 50, 90, and 20. Which one has to be its root? Which side of 20 do the other two have to go on if we're going to visit `[50, 90]` *before* we visit 20?

```text
[90, 50, 10, 20]      [10, 50, 90, 20]

        10             10
       /  \              \
      50   20             20
     /                   /
    90                  50
                          \
                           90
```

In that second tree, 50 already has 90 as its right child. If we make 50 the left child of 20, we get 90 along with it. In the first tree, 50 and 90 are also bigger than 20. Why do they stay where they are? Because we have to visit both of them *before 10*.

## The Right Spine

When performing an in-order traversal of any binary tree whatsoever, what node do we visit last? The node reached by starting at the root and going right as long as we can. That "right-most" node might have a left subtree, but we'll have visited that whole subtree before we visit the node itself (in-order).

The "right-hand edge" of a tree is called its **right spine**. Another way of saying the above is that the last node visited in-order is the last node on the tree's right spine. There's also the **left spine**, which consists of the nodes along the tree's left-most edge.

When a new value is appended to our array it must become the right-most node in our tree, so that it will be visited last when we visit the nodes in-order. Naively placing it there isn't guaranteed to preserve the min-heap property, though, e.g., adding `20` to `[10,50,90]` by modifying the tree like this doesn't work:

```text
   [10, 50, 90]   ----->  [10, 50, 90, 20]
                          # No longer a min-heap!!
        10                10
          \                 \
          50      ----->    50
            \                 \
            90                90
                                \
                                20
```

We will reproduce the original array with an in-order traversal of this tree, but it's no longer a min-heap. First, `20` has to be a descendant of `10` since it's larger, and it has to be in `10`'s right subtree since it comes after it in the original array.

But that right subtree also has to be a min-heap, which means `20` must be the root since it's the minimum of `[50, 90, 20]`. If we want to visit `[50, 90]` first then that must be the left subtree of `20`.

Where does a new value `x` have to go?

1. We appended `x`, so we have to visit it last in order. That makes it the last node on the new right spine. It can have a left child, but its right child has to be empty.
2. Say we make `x` the right child of `b`. What happens to the old right subtree of `b`? We still have to visit `b`, then that whole subtree, then `x`. So the old right subtree of `b` becomes the left subtree of `x`.
3. Which node on the old right spine can be the parent of `x`? Say the spine is `a → b → c → d` and `b < x < c`. Put `x` any higher and `b` ends up below `x`, even though `b` is smaller. Put it any lower and `c` ends up above `x`, even though `c` is larger. So `b` has to be the parent of `x`, and `c` has to be its left child.

Values increase as we go down the spine. So if we keep the spine in a stack, we can start at the tip and pop until we reach a value smaller than `x` or the stack is empty. If `x` is larger than the tip, it goes in the tip's empty right child slot. If `x` is smaller than the root, it becomes the new root with the whole old tree on its left.

Say we've worked up to `[10, 50, 90]` and next comes `20`.

1. The stack is `[10, 50, 90]`. Is 90 bigger than 20? Yes. Pop it.
2. Is 50 bigger than 20? Yes. Pop it. What's the right child of 50 at this point? Still 90. All we've done so far is pop two entries off a stack.
3. Is 10 bigger than 20? No. So 20 becomes the right child of 10, and the *last* node we popped (50) becomes the left child of 20.
4. Push 20. Follow the right children in the drawing. Which nodes do we visit? That's our new stack, `[10, 20]`.

What if we never pop anything? What if we pop everything, including the root? Try each case in the [insertion animation](insertion.html).

Here's the loop. A new node starts with both children set to `None`.

```python
def cartesian_tree(array):
    root = None
    spine = []

    for value in array:
        node = Node(value, None, None)

        last_popped = None
        while spine and spine[-1].value > value:
            last_popped = spine.pop()

        node.left = last_popped

        if spine:
            spine[-1].right = node
        else:
            root = node
        spine.append(node)
    return root
```

Why is this `O(n)` if there's a loop inside the loop? Pick any node. How many times do we push it? Once. How many times *can* we pop it? Once. Over the whole array that's `n` pushes and at most `n` pops. The stack itself can grow to size `n` (on what input?).

What about equal values? For `[10, 10]`, say we want the *first* 10 to be the root. We can use `(value, index)` to break ties. Since we read left to right, the strict `>` in the loop already does what we want. The second 10 becomes the right child of the first.

## The Monotonic Stack

A **monotonic stack** is a stack whose values remain in order as we push things onto it. The values are either monotonically increasing (never decreasing) or monotonically decreasing (never increasing). For example, to push `x` onto an increasing stack, we pop until the stack is empty or its top is less than or equal to `x`, then push `x`.

The code that drives a monotonic stack is exactly the code that maintains the right spine of a Cartesian tree as we build it. A solution that uses a monotonic stack usually never constructs the tree itself. But the logic of the problem is almost always easier to express in terms of the tree than in terms of what gets pushed and popped.

Think of the stack after each push as a snapshot of the tree's right spine at that moment. Look at it the other way around and the finished tree is a kind of time-lapse photo of the stack as we built it. We can still see the parts we popped, each tucked into the left subtree of the node that displaced it.

## Largest Rectangle in a Histogram

Say we have three bars of width 1 and heights `[8, 4, 6]`. What's the largest rectangle that fits under those bars?

```text
    4
   / \
  8   6
```

If the rectangle is 8 units tall, how wide can it be? One bar. What about 6 units tall? Still one bar. But at height 4 we can use all three bars, giving us an area of `4 * 3 = 12`.

Where can we read those widths off the tree? Each subtree is a contiguous run of bars (think about the in-order traversal). Every bar in that run is at least as tall as its root. With distinct heights, going one bar farther on either side means running out of bars or hitting a shorter ancestor. So the widest rectangle we can draw at a node's height, through that node's bar, has width equal to its subtree size.

Take a look at `largest_rectangle`. Once we have the tree, what do we have to maximize? [monotonic_stack_cartesian.py](monotonic_stack_cartesian.py)

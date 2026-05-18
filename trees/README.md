# Trees

What distinguishes a tree from other graphs?

It's usually best to think first in terms of undirected graphs.

Let G = (V,E) be an undirected graph. V is the set of vertexes. E is the set of edges. |V| and |E| are the number of vertexes and edges, respectively.

An undirected graph G is a tree if any of the following equivalent conditions hold:

1. G is connected and acyclic
2. For any two vertexes v,w in G there is EXACTLY one path between v and w
3. (Minimally connected): G is connected and deleting a single edge makes G disconnected
4. (Maximally acyclic): G is acyclic and adding a single edge creates a cycle in G
5. (Euler's formula) G is connected and |V| = |E| + 1

In the *directed* context there are a few days to define a tree. One is to say it's a directed graph with one vertex called the root such that there's exactly one path from the root to every other vertex in the graph.

This is sometimes called an *arboresence* in formal graph theory: <https://en.wikipedia.org/wiki/Arborescence_(graph_theory)>

Remember:

1. A vertex in a directed graph is a *source* if it has an in-degree of 0, i.e., no incoming edges. If a directed graph is acyclic and has a single source then it's a (directed) tree.
2. A directed graph is acyclic if and only if it has a valid topoloigical sorting.

So one way to check if a directed graph is a tree is to check whether it has one source and can be topologically sorted. If both are the case then it's a tree, otherwise it's not.

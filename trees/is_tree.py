from collections import deque

def graph_in_degrees(adj_list):
    """Calculate in-degree for each node. Returns dict."""
    in_degrees = {v: 0 for v in adj_list}

    for u in adj_list:
        for v in adj_list[u]:
            in_degrees[v] += 1

    return in_degrees


def graph_get_sources(adj_list):
    in_degrees = graph_in_degrees(adj_list)
    return [v for v in adj_list if in_degrees[v] == 0]

def graph_count_edges(adj_list):
    """Count total edges."""
    return sum(len(neighbors) for neighbors in adj_list.values())

def topological_sort(adj_list):
    """
    Returns number of vertexes that can be topologically sorted
    A directed graph is acyclic if and only if it can be topologically sorted
    """
    in_degrees = graph_in_degrees(adj_list)

    sources = [v for v in adj_list if in_degrees[v] == 0]
    queue = deque(sources)
    topo_count = 0

    while queue:
        u = queue.popleft()
        topo_count += 1
        for v in adj_list[u]:
            in_degrees[v] -= 1
            if in_degrees[v] == 0:
                queue.append(v)

    return topo_count

def is_binary_tree(adj_list):
    """Check if all nodes have out-degree ≤ 2."""
    return all(len(neighbors) <= 2 for neighbors in adj_list.values())

def classify_graph(adj_list):
    """
    Classify as BINARY TREE, TREE, or GRAPH.
    Use topological sorting to determine whether there's a cycle
    """
    n = len(adj_list)

    if graph_count_edges(adj_list) != n - 1:
        return "GRAPH"

    sources = graph_get_sources(adj_list)
    if len(sources) != 1:
        return "GRAPH"

    if topological_sort(adj_list) != n:
        # Must have a cycle
        return "GRAPH"

    return "BINARY TREE" if is_binary_tree(adj_list) else "TREE"

tree = {
    1: [2,3,6],
    2: [4],
    3: [],
    4: [5],
    5: []
}

print(classify_graph(tree))

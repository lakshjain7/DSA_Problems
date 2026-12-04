"""
1697. Checking Existence of Edge Length Limited Paths
Difficulty: Hard
Topics: Array, Two Pointers, Union Find, Graph, Sorting

Problem:
An undirected graph of n nodes is defined by edgeList, where
edgeList[i] = [u_i, v_i, dis_i] denotes an edge between nodes u_i and v_i
with distance dis_i. Note that there may be multiple edges between two nodes.

Given an array queries, where queries[j] = [p_j, q_j, limit_j], your task is
to determine for each queries[j] whether there is a path between p_j and q_j
such that each edge on the path has a distance STRICTLY LESS THAN limit_j.

Return a boolean array answer, where answer.length == queries.length and the
j-th value of answer is true if there is a path for queries[j], and false
otherwise.

Example 1:
    Input: n = 3, edgeList = [[0,1,2],[1,2,4],[2,0,8],[1,0,16]],
           queries = [[0,1,2],[0,2,5]]
    Output: [false, true]
    Explanation: Edges 0-1 have distances 2 and 16; neither is < 2, so the
    first query is false. For the second, 0 -> 1 (2) -> 2 (4) uses edges
    all < 5, so it is true.

Example 2:
    Input: n = 5, edgeList = [[0,1,10],[1,2,5],[2,3,9],[3,4,13]],
           queries = [[0,4,14],[1,4,13]]
    Output: [true, false]

Constraints:
    2 <= n <= 10^5
    1 <= edgeList.length, queries.length <= 10^5
    edgeList[i].length == 3
    queries[j].length == 3
    0 <= u_i, v_i, p_j, q_j <= n - 1
    u_i != v_i
    p_j != q_j
    1 <= dis_i, limit_j <= 10^9
    There may be multiple edges between two nodes.

Approach (Offline queries + Union-Find):
    Answering each query with a fresh BFS is O(Q * (V + E)) — too slow.

    Key observation: the set of usable edges for a query only depends on its
    limit, and it GROWS as the limit grows. So process queries offline in
    increasing order of limit:
      1. Sort edges by distance.
      2. Sort query indices by limit.
      3. Sweep: for each query (in limit order), union every edge whose
         distance < limit that has not been added yet (pointer into edges).
      4. The query is true iff find(p) == find(q).
    Because limits are non-decreasing, each edge is unioned at most once —
    the edge pointer only moves forward (a two-pointer sweep).

    This is essentially Kruskal's algorithm interleaved with the queries:
    two nodes are connected using edges < L iff they are in the same
    component of the graph restricted to those edges.

Complexity:
    Time:  O(E log E + Q log Q + (E + Q) * α(n))
    Space: O(n + Q) for DSU and the sorted query order / answers.

Alternative (Online, for comparison):
    Build a minimum spanning forest, then the minimax edge on the MST path
    between p and q is the smallest possible "max edge" on any p-q path;
    answer = (minimax < limit). Requires LCA with binary lifting storing max
    edge weight — O((V + Q) log V) and supports online queries, but is much
    more code. Below we include a simple BFS-per-query brute force used to
    validate correctness in tests.
"""

from collections import defaultdict, deque
from typing import List


class DSU:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:  # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1


def distance_limited_paths_exist(
    n: int, edgeList: List[List[int]], queries: List[List[int]]
) -> List[bool]:
    edges = sorted(edgeList, key=lambda e: e[2])
    order = sorted(range(len(queries)), key=lambda j: queries[j][2])
    dsu = DSU(n)
    ans = [False] * len(queries)
    e = 0
    for j in order:
        p, q, limit = queries[j]
        while e < len(edges) and edges[e][2] < limit:
            dsu.union(edges[e][0], edges[e][1])
            e += 1
        ans[j] = dsu.find(p) == dsu.find(q)
    return ans


def distance_limited_paths_bfs(
    n: int, edgeList: List[List[int]], queries: List[List[int]]
) -> List[bool]:
    """Brute force: BFS per query using only edges < limit. O(Q * (V + E))."""
    adj = defaultdict(list)
    for u, v, d in edgeList:
        adj[u].append((v, d))
        adj[v].append((u, d))
    res = []
    for p, q, limit in queries:
        seen = {p}
        dq = deque([p])
        found = False
        while dq:
            u = dq.popleft()
            if u == q:
                found = True
                break
            for v, d in adj[u]:
                if d < limit and v not in seen:
                    seen.add(v)
                    dq.append(v)
        res.append(found)
    return res


if __name__ == "__main__":
    f = distance_limited_paths_exist
    assert f(3, [[0, 1, 2], [1, 2, 4], [2, 0, 8], [1, 0, 16]],
             [[0, 1, 2], [0, 2, 5]]) == [False, True]
    assert f(5, [[0, 1, 10], [1, 2, 5], [2, 3, 9], [3, 4, 13]],
             [[0, 4, 14], [1, 4, 13]]) == [True, False]

    # Strictness: edge equal to limit is NOT usable
    assert f(2, [[0, 1, 5]], [[0, 1, 5], [0, 1, 6]]) == [False, True]
    # Disconnected graph
    assert f(4, [[0, 1, 1], [2, 3, 1]], [[0, 3, 100], [2, 3, 2]]) == [False, True]
    # Multiple parallel edges — the cheapest one matters
    assert f(2, [[0, 1, 50], [0, 1, 3], [1, 0, 20]], [[1, 0, 4]]) == [True]
    # Queries given out of order; answers must map back to original indices
    assert f(3, [[0, 1, 1], [1, 2, 10]],
             [[0, 2, 11], [0, 2, 2], [0, 1, 2]]) == [True, False, True]

    import random
    random.seed(1697)
    for _ in range(300):
        n = random.randint(2, 8)
        edges = []
        for _ in range(random.randint(1, 12)):
            u, v = random.sample(range(n), 2)
            edges.append([u, v, random.randint(1, 10)])
        qs = []
        for _ in range(random.randint(1, 8)):
            p, q = random.sample(range(n), 2)
            qs.append([p, q, random.randint(1, 12)])
        assert f(n, edges, qs) == distance_limited_paths_bfs(n, edges, qs), (n, edges, qs)

    print("All tests passed for 1697. Checking Existence of Edge Length Limited Paths")

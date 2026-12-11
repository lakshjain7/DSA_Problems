"""
2421. Number of Good Paths
Difficulty: Hard
Topics: Array, Hash Table, Tree, Graph, Union Find, Sorting

Problem:
There is a tree (i.e. a connected, undirected graph with no cycles) consisting
of n nodes numbered from 0 to n - 1 and exactly n - 1 edges.

You are given a 0-indexed integer array vals of length n where vals[i] denotes
the value of the ith node. You are also given a 2D integer array edges where
edges[i] = [ai, bi] denotes that there exists an undirected edge connecting
nodes ai and bi.

A good path is a simple path that satisfies the following conditions:
    1. The starting node and the ending node have the same value.
    2. All nodes between the starting node and the ending node have values
       less than or equal to the starting node (i.e. the starting node's value
       should be the maximum value along the path).
Return the number of distinct good paths.
Note that a path and its reverse are counted as the same path. A single node
is also considered a valid path.

Example 1:
    Input: vals = [1,3,2,1,3], edges = [[0,1],[0,2],[2,3],[2,4]]
    Output: 6
    Explanation: 5 single-node paths + 1 path 1 -> 0 -> 2 -> 4.
Example 2:
    Input: vals = [1,1,2,2,3], edges = [[0,1],[1,2],[2,3],[2,4]]
    Output: 7
Example 3:
    Input: vals = [1], edges = []
    Output: 1

Constraints:
    n == vals.length
    1 <= n <= 3 * 10^4
    0 <= vals[i] <= 10^5
    edges.length == n - 1
    edges[i].length == 2
    0 <= ai, bi < n
    ai != bi
    edges represents a valid tree.

Approach (Union-Find, process values in increasing order):
    Activate nodes in increasing order of value. When processing value v,
    union every node with value v to each neighbour whose value <= v (those
    neighbours are already "active"). Now every component contains only
    values <= v, so any two nodes of value v in the same component are joined
    by a path whose maximum is v -> a good path.
    For each component, if it contains k nodes of value v, it contributes
    k * (k - 1) / 2 good paths. Add n for the single-node paths.

    Why it works: a path between two value-v nodes is good iff every node on
    it is <= v, which is exactly "they are connected in the subgraph induced
    by nodes with value <= v". Since it's a tree, that path is unique, so no
    double counting.

Complexity:
    Time:  O(n log n) for sorting + O(n * α(n)) for union-find
    Space: O(n)

Alternative (sort edges by max endpoint, track count of max value per root):
    Sort edges by max(vals[a], vals[b]). Each root stores (maxVal, count of
    nodes with that maxVal). When merging two roots with equal maxVal, add
    cntA * cntB to the answer and sum counts; otherwise the root with the
    larger maxVal absorbs the other unchanged.
"""
from collections import Counter, defaultdict
from typing import List


class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> int:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return ra
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return ra


class Solution:
    def numberOfGoodPaths(self, vals: List[int], edges: List[List[int]]) -> int:
        n = len(vals)
        adj = defaultdict(list)
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)

        groups = defaultdict(list)
        for i, v in enumerate(vals):
            groups[v].append(i)

        dsu = DSU(n)
        ans = n  # single-node paths
        for v in sorted(groups):
            nodes = groups[v]
            for u in nodes:
                for w in adj[u]:
                    if vals[w] <= v:
                        dsu.union(u, w)
            cnt = Counter(dsu.find(u) for u in nodes)
            for k in cnt.values():
                ans += k * (k - 1) // 2
        return ans

    def numberOfGoodPathsEdgeSort(self, vals: List[int], edges: List[List[int]]) -> int:
        n = len(vals)
        parent = list(range(n))
        maxv = vals[:]          # max value in the component (valid at root)
        cnt = [1] * n           # how many nodes have value == maxv[root]

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        ans = n
        for a, b in sorted(edges, key=lambda e: max(vals[e[0]], vals[e[1]])):
            ra, rb = find(a), find(b)
            if maxv[ra] == maxv[rb]:
                ans += cnt[ra] * cnt[rb]
                parent[rb] = ra
                cnt[ra] += cnt[rb]
            elif maxv[ra] > maxv[rb]:
                parent[rb] = ra
            else:
                parent[ra] = rb
        return ans


if __name__ == "__main__":
    sol = Solution()
    cases = [
        ([1, 3, 2, 1, 3], [[0, 1], [0, 2], [2, 3], [2, 4]], 6),
        ([1, 1, 2, 2, 3], [[0, 1], [1, 2], [2, 3], [2, 4]], 7),
        ([1], [], 1),
        ([2, 2, 2], [[0, 1], [1, 2]], 6),            # 3 singles + 3 pairs
        ([2, 5, 2], [[0, 1], [1, 2]], 3),            # 5 blocks the 2s
        ([5, 1, 5], [[0, 1], [1, 2]], 4),
        ([2, 4, 1, 2, 2, 5, 3, 4, 4],
         [[0, 1], [2, 1], [0, 3], [4, 1], [4, 5], [3, 6], [7, 5], [2, 8]], 11),
    ]
    for vals, edges, exp in cases:
        assert sol.numberOfGoodPaths(vals, edges) == exp, (vals, sol.numberOfGoodPaths(vals, edges))
        assert sol.numberOfGoodPathsEdgeSort(vals, edges) == exp

    # Randomized cross-check against brute force over all pairs
    import random
    def brute(vals, edges):
        n = len(vals); adj = defaultdict(list)
        for a, b in edges:
            adj[a].append(b); adj[b].append(a)
        total = n
        for s in range(n):
            stack = [(s, -1, vals[s])]
            while stack:
                u, p, mx = stack.pop()
                if u > s and vals[u] == vals[s] and mx <= vals[s]:
                    total += 1
                for w in adj[u]:
                    if w != p:
                        stack.append((w, u, max(mx, vals[w])))
        return total
    for _ in range(300):
        n = random.randint(1, 12)
        vals = [random.randint(0, 3) for _ in range(n)]
        edges = [[i, random.randint(0, i - 1)] for i in range(1, n)]
        b = brute(vals, edges)
        assert sol.numberOfGoodPaths(vals, edges) == b == sol.numberOfGoodPathsEdgeSort(vals, edges)
    print("All tests passed!")

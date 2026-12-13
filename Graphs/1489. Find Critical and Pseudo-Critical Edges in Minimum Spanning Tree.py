"""
1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree
Difficulty: Hard
Topics: Union Find, Graph, Sorting, Minimum Spanning Tree, Strongly Connected Component

Problem:
Given a weighted undirected connected graph with `n` vertices numbered from
0 to n - 1, and an array `edges` where edges[i] = [ai, bi, weighti]
represents a bidirectional and weighted edge between nodes ai and bi. A
minimum spanning tree (MST) is a subset of the graph's edges that connects
all vertices without cycles and with the minimum possible total edge weight.

Find all the critical and pseudo-critical edges in the given graph's MST.
An MST edge whose deletion from the graph would cause the MST weight to
increase is called a critical edge. On the other hand, a pseudo-critical
edge is that which can appear in some MSTs but not all.

Note that you can return the indices of the edges in any order.

Example 1:
    Input: n = 5, edges = [[0,1,1],[1,2,1],[2,3,2],[0,3,2],[0,4,3],[3,4,3],[1,4,6]]
    Output: [[0,1],[2,3,4,5]]
    Explanation: Edges 0 and 1 appear in all MSTs -> critical.
    Edges 2, 3, 4, and 5 are only part of some MSTs -> pseudo-critical.

Example 2:
    Input: n = 4, edges = [[0,1,1],[1,2,1],[2,3,1],[0,3,1]]
    Output: [[],[0,1,2,3]]
    Explanation: All 4 edges have equal weight, so any 3 of them form an MST.

Constraints:
    2 <= n <= 100
    1 <= edges.length <= min(200, n * (n - 1) / 2)
    edges[i].length == 3
    0 <= ai < bi < n
    1 <= weighti <= 1000
    All pairs (ai, bi) are distinct.

Approach (Kruskal with forced / forbidden edge):
    1. Sort edge indices by weight and compute the true MST weight `best`
       with Kruskal + union-find.
    2. For every edge e:
       - EXCLUDE e and rerun Kruskal. If the graph becomes disconnected or the
         weight exceeds `best`, e is CRITICAL (every MST needs it).
       - Otherwise, INCLUDE e first (union its endpoints, add its weight) and
         run Kruskal on the rest. If the total equals `best`, e belongs to at
         least one MST -> PSEUDO-CRITICAL. (If not, e is in no MST at all.)

    Why it works: an edge is in some MST iff the cheapest spanning tree that
    contains it costs `best`; it is in every MST iff removing it forces a
    strictly larger cost.

Complexity:
    Time:  O(E^2 * alpha(n)) after an O(E log E) sort -- two Kruskal passes per edge.
           With E <= 200 this is tiny.
    Space: O(n + E)

Alternative (linear-time-per-weight-group via bridges, O(E log E)):
    Process edges in groups of equal weight. Contract components from lighter
    groups; within a group, drop self-loops (in no MST). In the multigraph of
    the remaining group edges between components, an edge that is a BRIDGE is
    critical, every other is pseudo-critical. (Kept here as a note -- the
    Kruskal version below is the standard interview answer, and a brute force
    over all spanning trees is used in the tests to validate it.)
"""

from typing import List, Optional
from itertools import combinations


class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.components -= 1
        return True


class Solution:
    def findCriticalAndPseudoCriticalEdges(self, n: int,
                                           edges: List[List[int]]) -> List[List[int]]:
        order = sorted(range(len(edges)), key=lambda i: edges[i][2])
        INF = float("inf")

        def kruskal(skip: int = -1, force: int = -1) -> float:
            dsu = DSU(n)
            total = 0
            if force != -1:
                a, b, w = edges[force]
                dsu.union(a, b)
                total += w
            for i in order:
                if i == skip or i == force:
                    continue
                a, b, w = edges[i]
                if dsu.union(a, b):
                    total += w
            return total if dsu.components == 1 else INF

        best = kruskal()
        critical: List[int] = []
        pseudo: List[int] = []
        for i in range(len(edges)):
            if kruskal(skip=i) > best:
                critical.append(i)
            elif kruskal(force=i) == best:
                pseudo.append(i)
        return [critical, pseudo]


def brute(n: int, edges: List[List[int]]) -> List[List[int]]:
    """Enumerate every spanning tree (only for tiny graphs)."""
    best: Optional[int] = None
    msts: List[set] = []
    for combo in combinations(range(len(edges)), n - 1):
        dsu = DSU(n)
        ok = all(dsu.union(edges[i][0], edges[i][1]) for i in combo)
        if not ok:
            continue
        w = sum(edges[i][2] for i in combo)
        if best is None or w < best:
            best, msts = w, [set(combo)]
        elif w == best:
            msts.append(set(combo))
    in_all = set.intersection(*msts)
    in_any = set.union(*msts)
    return [sorted(in_all), sorted(in_any - in_all)]


def norm(res: List[List[int]]) -> List[List[int]]:
    return [sorted(res[0]), sorted(res[1])]


if __name__ == "__main__":
    s = Solution()
    assert norm(s.findCriticalAndPseudoCriticalEdges(
        5, [[0, 1, 1], [1, 2, 1], [2, 3, 2], [0, 3, 2], [0, 4, 3], [3, 4, 3], [1, 4, 6]]
    )) == [[0, 1], [2, 3, 4, 5]]
    assert norm(s.findCriticalAndPseudoCriticalEdges(
        4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]
    )) == [[], [0, 1, 2, 3]]
    # tree: every edge is critical
    assert norm(s.findCriticalAndPseudoCriticalEdges(
        4, [[0, 1, 5], [1, 2, 3], [1, 3, 7]]
    )) == [[0, 1, 2], []]
    # two nodes, single edge
    assert norm(s.findCriticalAndPseudoCriticalEdges(2, [[0, 1, 1]])) == [[0], []]
    # heavy edge in no MST
    assert norm(s.findCriticalAndPseudoCriticalEdges(
        3, [[0, 1, 1], [1, 2, 1], [0, 2, 5]]
    )) == [[0, 1], []]

    # randomized cross-check against brute force on small graphs
    import random
    random.seed(1489)
    for _ in range(300):
        n = random.randint(2, 6)
        all_pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        # ensure connectivity with a random spanning path, then add extras
        perm = list(range(n))
        random.shuffle(perm)
        chosen = {tuple(sorted((perm[i], perm[i + 1]))) for i in range(n - 1)}
        for p in all_pairs:
            if random.random() < 0.4:
                chosen.add(p)
        edges = [[a, b, random.randint(1, 3)] for a, b in sorted(chosen)]
        assert norm(s.findCriticalAndPseudoCriticalEdges(n, edges)) == brute(n, edges), (n, edges)
    print("All tests passed!")

"""
834. Sum of Distances in Tree
Difficulty: Hard
Topics: Dynamic Programming, Tree, Depth-First Search, Graph (Rerooting)

Problem:
There is an undirected connected tree with n nodes labeled from 0 to n - 1 and
n - 1 edges.

You are given the integer n and the array edges where edges[i] = [ai, bi]
indicates that there is an edge between nodes ai and bi in the tree.

Return an array answer of length n where answer[i] is the sum of the distances
between the ith node in the tree and all other nodes.

Example 1:
    Input: n = 6, edges = [[0,1],[0,2],[2,3],[2,4],[2,5]]
    Output: [8,12,6,10,10,10]
    Explanation: dist(0,1) + dist(0,2) + dist(0,3) + dist(0,4) + dist(0,5)
    equals 1 + 1 + 2 + 2 + 2 = 8. Hence, answer[0] = 8, and so on.

Example 2:
    Input: n = 1, edges = []
    Output: [0]

Example 3:
    Input: n = 2, edges = [[1,0]]
    Output: [1,1]

Constraints:
    1 <= n <= 3 * 10^4
    edges.length == n - 1
    edges[i].length == 2
    0 <= ai, bi < n
    ai != bi
    The given input represents a valid tree.

Approach (Rerooting DP, two DFS passes):
    Running BFS from every node is O(n^2) - too slow for 3*10^4.

    Pass 1 (post-order, rooted at 0): compute
        count[u] = number of nodes in u's subtree
        sub[u]   = sum of distances from u to nodes in its subtree
                 = sum over children c of (sub[c] + count[c])
    Then answer[0] = sub[0].

    Pass 2 (pre-order): move the root from parent u to child c. The count[c]
    nodes in c's subtree each get 1 closer; the other n - count[c] nodes each
    get 1 farther:
        answer[c] = answer[u] - count[c] + (n - count[c])

    Both passes are iterative to avoid Python recursion limits on a path-shaped
    tree of 3*10^4 nodes.

Complexity:
    Time:  O(n)  - two linear traversals
    Space: O(n)  - adjacency list, arrays, explicit stack
"""
from collections import deque
from typing import List


class Solution:
    def sumOfDistancesInTree(self, n: int, edges: List[List[int]]) -> List[int]:
        adj: List[List[int]] = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)

        # Iterative DFS order from root 0, recording parents.
        parent = [-1] * n
        order: List[int] = []
        stack = [0]
        seen = [False] * n
        seen[0] = True
        while stack:
            u = stack.pop()
            order.append(u)
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    parent[v] = u
                    stack.append(v)

        # Pass 1: post-order (reverse of pre-order) to fill count and sub.
        count = [1] * n
        sub = [0] * n
        for u in reversed(order):
            p = parent[u]
            if p != -1:
                count[p] += count[u]
                sub[p] += sub[u] + count[u]

        # Pass 2: pre-order rerooting.
        ans = [0] * n
        ans[0] = sub[0]
        for u in order:
            p = parent[u]
            if p != -1:
                ans[u] = ans[p] - count[u] + (n - count[u])
        return ans


class SolutionRecursive:
    """
    Same rerooting idea written recursively - shorter and closer to how it is
    usually explained, but needs a raised recursion limit for deep trees.
    """

    def sumOfDistancesInTree(self, n: int, edges: List[List[int]]) -> List[int]:
        import sys
        sys.setrecursionlimit(max(10_000, 2 * n + 100))
        adj: List[List[int]] = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        count = [1] * n
        ans = [0] * n

        def post(u: int, p: int) -> None:
            for v in adj[u]:
                if v != p:
                    post(v, u)
                    count[u] += count[v]
                    ans[u] += ans[v] + count[v]

        def pre(u: int, p: int) -> None:
            for v in adj[u]:
                if v != p:
                    ans[v] = ans[u] - count[v] + (n - count[v])
                    pre(v, u)

        post(0, -1)
        pre(0, -1)
        return ans


def brute(n: int, edges: List[List[int]]) -> List[int]:
    adj: List[List[int]] = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    res = []
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    q.append(v)
        res.append(sum(dist))
    return res


if __name__ == "__main__":
    import random
    for S in (Solution, SolutionRecursive):
        s = S()
        assert s.sumOfDistancesInTree(6, [[0, 1], [0, 2], [2, 3], [2, 4], [2, 5]]) == [8, 12, 6, 10, 10, 10]
        assert s.sumOfDistancesInTree(1, []) == [0]
        assert s.sumOfDistancesInTree(2, [[1, 0]]) == [1, 1]
        # Path 0-1-2-3
        assert s.sumOfDistancesInTree(4, [[0, 1], [1, 2], [2, 3]]) == [6, 4, 4, 6]
        # Star centred at 3
        assert s.sumOfDistancesInTree(4, [[3, 0], [3, 1], [3, 2]]) == [5, 5, 5, 3]
    random.seed(3)
    for _ in range(200):
        n = random.randint(1, 15)
        edges = [[i, random.randrange(i)] for i in range(1, n)]
        perm = list(range(n))
        random.shuffle(perm)
        edges = [[perm[a], perm[b]] for a, b in edges]
        exp = brute(n, edges)
        assert Solution().sumOfDistancesInTree(n, edges) == exp
        assert SolutionRecursive().sumOfDistancesInTree(n, edges) == exp
    # Deep path stress test: iterative version must not hit recursion limit.
    n = 30000
    res = Solution().sumOfDistancesInTree(n, [[i, i + 1] for i in range(n - 1)])
    assert res[0] == n * (n - 1) // 2 and res[-1] == res[0]
    print("All tests passed for 834. Sum of Distances in Tree")

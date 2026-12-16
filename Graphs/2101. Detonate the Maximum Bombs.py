"""
2101. Detonate the Maximum Bombs
Difficulty: Medium
Topics: Array, Math, Depth-First Search, Breadth-First Search, Graph, Geometry

Problem:
You are given a list of bombs. The range of a bomb is defined as the area
where its effect can be felt. This area is in the shape of a circle with the
center as the location of the bomb.

The bombs are represented by a 0-indexed 2D integer array bombs where
bombs[i] = [xi, yi, ri]. xi and yi denote the X-coordinate and Y-coordinate
of the location of the ith bomb, whereas ri denotes the radius of its range.

You may choose to detonate a single bomb. When a bomb is detonated, it will
detonate all bombs that lie in its range. These bombs will further detonate
the bombs that lie in their ranges.

Given the list of bombs, return the maximum number of bombs that can be
detonated if you are allowed to detonate only one bomb.

Example 1:
    Input: bombs = [[2,1,3],[6,1,4]]
    Output: 2
    Explanation: If we detonate the left bomb, the right bomb will not be
    affected. But if we detonate the right bomb, both bombs will be
    detonated. So the maximum bombs that can be detonated is
    max(1, 2) = 2.

Example 2:
    Input: bombs = [[1,1,5],[10,10,5]]
    Output: 1
    Explanation: Detonating either bomb will not detonate the other bomb,
    so the maximum number of bombs that can be detonated is 1.

Example 3:
    Input: bombs = [[1,2,3],[2,3,1],[3,4,2],[4,5,3],[5,6,4]]
    Output: 5
    Explanation: The best bomb to detonate is bomb 0 because it detonates
    bombs 1 and 2, bomb 2 detonates bomb 3, and bomb 3 detonates bomb 4.

Constraints:
    1 <= bombs.length <= 100
    bombs[i].length == 3
    1 <= xi, yi, ri <= 10^5

Approach (directed graph + DFS from every node):
Build a directed graph: there is an edge i -> j when bomb j lies inside bomb
i's circle, i.e. (xi-xj)^2 + (yi-yj)^2 <= ri^2. Squared distances keep the
check in exact integer arithmetic, with no floating-point sqrt.

The edges are directed because the radii differ: a big bomb can reach a
small one that cannot reach it back (Example 1). This is why union-find
does not work here, since reachability is not symmetric.

Detonating bomb s sets off exactly the nodes reachable from s. So run a DFS
(or BFS) from every node, count the reachable set, and take the maximum.

Complexity:
    Time:  O(n^3) in the worst case: building the graph is O(n^2), and each
           of the n traversals is O(V + E) = O(n^2). With n <= 100 this is ~10^6.
    Space: O(n^2) for the adjacency list.

Alternative:
BFS instead of DFS gives the same complexity. For much larger n you could
condense the strongly connected components (Tarjan or Kosaraju) into a DAG and
compute reachable-set sizes with bitsets, but at n <= 100 that is overkill.
"""
from collections import deque
from typing import List


def maximum_detonation(bombs: List[List[int]]) -> int:
    n = len(bombs)
    adj: List[List[int]] = [[] for _ in range(n)]
    for i in range(n):
        xi, yi, ri = bombs[i]
        r2 = ri * ri
        for j in range(n):
            if i != j:
                dx, dy = xi - bombs[j][0], yi - bombs[j][1]
                if dx * dx + dy * dy <= r2:
                    adj[i].append(j)

    best = 0
    for s in range(n):
        seen = [False] * n
        seen[s] = True
        stack = [s]
        count = 0
        while stack:
            u = stack.pop()
            count += 1
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        best = max(best, count)
        if best == n:
            break
    return best


def maximum_detonation_bfs(bombs: List[List[int]]) -> int:
    """Alternative: BFS traversal per starting bomb."""
    n = len(bombs)

    def reaches(i: int, j: int) -> bool:
        dx = bombs[i][0] - bombs[j][0]
        dy = bombs[i][1] - bombs[j][1]
        return dx * dx + dy * dy <= bombs[i][2] ** 2

    best = 0
    for s in range(n):
        seen = {s}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in range(n):
                if v not in seen and reaches(u, v):
                    seen.add(v)
                    q.append(v)
        best = max(best, len(seen))
    return best


if __name__ == "__main__":
    import random

    cases = [
        ([[2, 1, 3], [6, 1, 4]], 2),
        ([[1, 1, 5], [10, 10, 5]], 1),
        ([[1, 2, 3], [2, 3, 1], [3, 4, 2], [4, 5, 3], [5, 6, 4]], 5),
        ([[1, 1, 1]], 1),
        # exactly on the boundary counts as in range (3-4-5 triangle)
        ([[1, 1, 5], [4, 5, 1]], 2),
        # chain in one direction only
        ([[1, 1, 2], [3, 1, 2], [5, 1, 2], [7, 1, 1]], 4),
        # large coordinates, no float issues
        ([[100000, 100000, 100000], [1, 1, 1]], 1),
    ]
    for bombs, exp in cases:
        assert maximum_detonation(bombs) == exp, (bombs, maximum_detonation(bombs))
        assert maximum_detonation_bfs(bombs) == exp, bombs

    for _ in range(200):
        n = random.randint(1, 15)
        bombs = [[random.randint(1, 20), random.randint(1, 20), random.randint(1, 8)]
                 for _ in range(n)]
        assert maximum_detonation(bombs) == maximum_detonation_bfs(bombs)

    print("All tests passed for 2101.")

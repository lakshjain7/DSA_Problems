"""
2290. Minimum Obstacle Removal to Reach Corner
Difficulty: Hard
Topics: Array, Breadth-First Search, Graph, Heap (Priority Queue), Matrix,
        Shortest Path, 0-1 BFS

Problem:
You are given a 0-indexed 2D integer array `grid` of size m x n. Each cell has
one of two values:
  - 0 represents an empty cell,
  - 1 represents an obstacle that may be removed.
You can move up, down, left, or right from and to an empty cell.

Return the minimum number of obstacles to remove so you can move from the
upper left corner (0, 0) to the lower right corner (m - 1, n - 1).

Example 1:
  Input: grid = [[0,1,1],[1,1,0],[1,1,0]]
  Output: 2
  Explanation: Remove the obstacles at (0, 1) and (0, 2) to create a path.

Example 2:
  Input: grid = [[0,1,0,0,0],[0,1,0,1,0],[0,0,0,1,0]]
  Output: 0
  Explanation: We can move from (0, 0) to (2, 4) without removing obstacles.

Constraints:
  m == grid.length
  n == grid[i].length
  1 <= m, n <= 10^5
  2 <= m * n <= 10^5
  grid[i][j] is either 0 or 1.
  grid[0][0] == grid[m - 1][n - 1] == 0

Approach (0-1 BFS):
  Model each cell as a node. Stepping into a neighbour costs grid[nr][nc]
  (1 if we must remove an obstacle there, else 0). We need the shortest path
  in a graph whose edge weights are only 0 or 1.

  0-1 BFS solves this in linear time using a deque instead of a heap:
    - pop the front cell (it currently has the smallest tentative distance),
    - for each neighbour, if d + w improves its distance, record it and push to
      the FRONT when w == 0 or the BACK when w == 1.
  This keeps the deque sorted by distance with at most two distinct values
  (d and d + 1) present at any time, which is exactly the invariant Dijkstra's
  heap would maintain, so every node is finalised with its true shortest
  distance.

Complexity:
  Time:  O(m * n)  -- each cell is relaxed a constant number of times
  Space: O(m * n)  -- distance array and deque

Alternative (Dijkstra with a min-heap):
  Same relaxation logic with heapq. Correct for any non-negative weights but
  costs O(mn log(mn)).
"""
import heapq
from collections import deque
from typing import List

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def minimumObstacles(grid: List[List[int]]) -> int:
    m, n = len(grid), len(grid[0])
    INF = float("inf")
    dist = [[INF] * n for _ in range(m)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        d = dist[r][c]
        if r == m - 1 and c == n - 1:
            return d
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n:
                w = grid[nr][nc]
                if d + w < dist[nr][nc]:
                    dist[nr][nc] = d + w
                    if w == 0:
                        dq.appendleft((nr, nc))
                    else:
                        dq.append((nr, nc))
    return dist[m - 1][n - 1]


def minimumObstacles_dijkstra(grid: List[List[int]]) -> int:
    m, n = len(grid), len(grid[0])
    INF = float("inf")
    dist = [[INF] * n for _ in range(m)]
    dist[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        d, r, c = heapq.heappop(heap)
        if d > dist[r][c]:
            continue
        if r == m - 1 and c == n - 1:
            return d
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n:
                nd = d + grid[nr][nc]
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    heapq.heappush(heap, (nd, nr, nc))
    return dist[m - 1][n - 1]


if __name__ == "__main__":
    import random

    for fn in (minimumObstacles, minimumObstacles_dijkstra):
        assert fn([[0, 1, 1], [1, 1, 0], [1, 1, 0]]) == 2
        assert fn([[0, 1, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 1, 0]]) == 0
        assert fn([[0, 0]]) == 0                       # minimal grid, row
        assert fn([[0], [0]]) == 0                     # minimal grid, column
        assert fn([[0, 1, 0]]) == 1                    # forced removal in a line
        assert fn([[0, 1, 1, 1, 0]]) == 3
        assert fn([[0, 1], [1, 0]]) == 1               # either detour costs 1
        # long zero-cost detour beats a short wall
        assert fn([[0, 1, 0],
                   [0, 1, 0],
                   [0, 0, 0]]) == 0

    random.seed(2290)
    for _ in range(200):
        m, n = random.randint(1, 8), random.randint(2, 8)
        g = [[random.randint(0, 1) for _ in range(n)] for _ in range(m)]
        g[0][0] = g[m - 1][n - 1] = 0
        assert minimumObstacles(g) == minimumObstacles_dijkstra(g)
    print("All tests passed for 2290. Minimum Obstacle Removal to Reach Corner")

"""
286. Walls and Gates
Difficulty: Medium
Topics: Array, Breadth-First Search, Matrix

Problem
-------
You are given an m x n grid `rooms` whose cells hold one of three values:
    -1          a wall or an obstacle
     0          a gate
     2147483647 (INF) an empty room

Fill each empty room with the distance to its nearest gate, moving only up,
down, left and right and never through walls. If a room cannot reach any gate,
leave it as INF. Modify `rooms` in place.

Example 1:
    Input:  [[INF, -1,   0, INF],
             [INF, INF, INF, -1],
             [INF, -1, INF,  -1],
             [0,   -1, INF, INF]]
    Output: [[3, -1, 0,  1],
             [2,  2, 1, -1],
             [1, -1, 2, -1],
             [0, -1, 3,  4]]

Example 2:
    Input:  [[-1]]
    Output: [[-1]]

Constraints:
    m == rooms.length, n == rooms[i].length
    1 <= m, n <= 250
    rooms[i][j] is -1, 0 or 2^31 - 1

Approach: multi-source BFS
--------------------------
Running a BFS from every empty room repeats a lot of work. Reverse the
direction instead: put ALL gates in the queue at distance 0 and expand outward
together.

BFS visits cells in non-decreasing order of distance, so the first time a room
is reached, it is reached from its nearest gate. A room that no longer holds
INF has already received its final answer, so the grid doubles as the visited
set.

Complexity
----------
    Time:  O(m * n) - each cell enters the queue at most once.
    Space: O(m * n) - the queue in the worst case (e.g. every cell is a gate).

Alternative: DFS from each gate
-------------------------------
Start a DFS at every gate and continue only while the new distance improves on
the stored one. It is also correct, but a room may be rewritten many times, so
the worst case is much slower than BFS. It is written with an explicit stack
because a path can be far longer than Python's recursion limit.
"""

from collections import deque
from typing import List

INF = 2**31 - 1
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def walls_and_gates(rooms: List[List[int]]) -> None:
    """Multi-source BFS. Modifies rooms in place."""
    if not rooms or not rooms[0]:
        return

    m, n = len(rooms), len(rooms[0])
    queue = deque((r, c) for r in range(m) for c in range(n) if rooms[r][c] == 0)

    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] == INF:
                rooms[nr][nc] = rooms[r][c] + 1
                queue.append((nr, nc))


def walls_and_gates_dfs(rooms: List[List[int]]) -> None:
    """Pruned iterative DFS from each gate. Modifies rooms in place."""
    if not rooms or not rooms[0]:
        return

    m, n = len(rooms), len(rooms[0])
    gates = [(r, c) for r in range(m) for c in range(n) if rooms[r][c] == 0]

    for gate in gates:
        stack = [gate]
        while stack:
            r, c = stack.pop()
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                # Walls (-1) and gates (0) can never be greater than a distance >= 1.
                if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] > rooms[r][c] + 1:
                    rooms[nr][nc] = rooms[r][c] + 1
                    stack.append((nr, nc))


if __name__ == "__main__":
    cases = [
        # Example 1
        (
            [[INF, -1, 0, INF], [INF, INF, INF, -1], [INF, -1, INF, -1], [0, -1, INF, INF]],
            [[3, -1, 0, 1], [2, 2, 1, -1], [1, -1, 2, -1], [0, -1, 3, 4]],
        ),
        # Single cells
        ([[-1]], [[-1]]),
        ([[0]], [[0]]),
        ([[INF]], [[INF]]),
        # Room sealed off by walls stays INF
        ([[0, -1, INF]], [[0, -1, INF]]),
        # Nearest of two gates wins
        ([[0, INF, INF, INF, 0]], [[0, 1, 2, 1, 0]]),
        # Open grid with one corner gate
        ([[0, INF], [INF, INF]], [[0, 1], [1, 2]]),
        # No gates at all
        ([[INF, INF], [-1, INF]], [[INF, INF], [-1, INF]]),
    ]

    for solve in (walls_and_gates, walls_and_gates_dfs):
        for grid, expected in cases:
            rooms = [row[:] for row in grid]
            solve(rooms)
            assert rooms == expected, (solve.__name__, grid, rooms, expected)

    # Maximum-size grid
    big = [[INF] * 250 for _ in range(250)]
    big[0][0] = 0
    walls_and_gates(big)
    assert big[249][249] == 498

    print("All tests passed!")

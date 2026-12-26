"""
864. Shortest Path to Get All Keys
Difficulty: Hard
Topics: Array, Bit Manipulation, Breadth-First Search, Matrix

Problem
-------
You are given an m x n grid where:
    '.'            is an empty cell
    '#'            is a wall
    '@'            is the starting point
    lowercase      letters are keys
    uppercase      letters are locks

One move walks one cell up, down, left or right. You cannot leave the grid or
enter a wall. Walking over a key picks it up. You can enter a lock only if you
hold the matching key.

For some 1 <= k <= 6, the grid contains exactly one key and one lock for each
of the first k letters of the alphabet. Return the fewest moves needed to
collect all keys, or -1 if it is impossible.

Example 1:
    Input:  grid = ["@.a..", "###.#", "b.A.B"]
    Output: 8

Example 2:
    Input:  grid = ["@..aA", "..B#.", "....b"]
    Output: 6

Example 3:
    Input:  grid = ["@Aa"]
    Output: -1

Constraints:
    1 <= m, n <= 30
    grid[i][j] is an English letter, '.', '#' or '@'
    There is exactly one '@'
    The number of keys is in the range [1, 6]
    Each key is unique and has a matching lock

Approach (BFS over position + key bitmask)
------------------------------------------
Position alone is not enough state: revisiting a cell is useful after picking
up a new key. The full state is (row, col, keys), where keys is a bitmask with
bit i set when the i-th key is held.

Every move costs 1, so BFS over these states reaches each one by a shortest
path. The first time a state holds all keys, its distance is the answer.
Marking states (not cells) as visited allows useful backtracking while keeping
the search finite: there are at most m * n * 2^k states.

Complexity (k = number of keys)
-------------------------------
Time:  O(m * n * 2^k), each state expands to 4 neighbours
Space: O(m * n * 2^k)

Alternative (compressed graph + Dijkstra)
-----------------------------------------
Only the start, keys and locks matter. BFS from each of these points, stopping
at any key or lock reached, to get a small weighted graph. Then run Dijkstra
over (point, keys). With P = 2k + 1 points this costs O(P * m * n) to build
the graph plus O(2^k * P^2 * log(2^k * P)) for Dijkstra, which is faster on
large open grids with few points of interest.
"""

import heapq
from collections import deque
from typing import Dict, List

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def shortest_path_all_keys(grid: List[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    start_row = start_col = all_keys = 0
    for r in range(rows):
        for c in range(cols):
            cell = grid[r][c]
            if cell == "@":
                start_row, start_col = r, c
            elif cell.islower():
                all_keys |= 1 << (ord(cell) - ord("a"))

    queue = deque([(start_row, start_col, 0, 0)])  # row, col, keys, moves
    visited = {(start_row, start_col, 0)}

    while queue:
        r, c, keys, moves = queue.popleft()
        if keys == all_keys:
            return moves

        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            cell = grid[nr][nc]
            if cell == "#":
                continue
            if cell.isupper() and not keys >> (ord(cell) - ord("A")) & 1:
                continue  # locked and we lack the key

            new_keys = keys
            if cell.islower():
                new_keys |= 1 << (ord(cell) - ord("a"))

            state = (nr, nc, new_keys)
            if state not in visited:
                visited.add(state)
                queue.append((nr, nc, new_keys, moves + 1))

    return -1


def shortest_path_all_keys_dijkstra(grid: List[str]) -> int:
    """Alternative: Dijkstra on a graph of only the start, keys and locks."""
    rows, cols = len(grid), len(grid[0])
    points = {
        grid[r][c]: (r, c)
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] not in ".#"
    }

    def distances_from(source: str) -> Dict[str, int]:
        found: Dict[str, int] = {}
        queue = deque([(*points[source], 0)])
        seen = {points[source]}
        while queue:
            r, c, dist = queue.popleft()
            cell = grid[r][c]
            if cell not in ".@" and cell != source:
                found[cell] = dist
                continue  # do not walk through another key or lock
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] != "#"
                    and (nr, nc) not in seen
                ):
                    seen.add((nr, nc))
                    queue.append((nr, nc, dist + 1))
        return found

    graph = {point: distances_from(point) for point in points}
    all_keys = sum(1 << (ord(p) - ord("a")) for p in points if p.islower())

    heap = [(0, "@", 0)]
    best = {("@", 0): 0}
    while heap:
        dist, point, keys = heapq.heappop(heap)
        if keys == all_keys:
            return dist
        if dist > best[(point, keys)]:
            continue  # stale entry
        for nxt, weight in graph[point].items():
            bit = 1 << (ord(nxt.lower()) - ord("a"))
            if nxt.isupper() and not keys & bit:
                continue
            state = (nxt, keys | bit if nxt.islower() else keys)
            new_dist = dist + weight
            if new_dist < best.get(state, float("inf")):
                best[state] = new_dist
                heapq.heappush(heap, (new_dist, *state))

    return -1


if __name__ == "__main__":
    import random

    cases = [
        (["@.a..", "###.#", "b.A.B"], 8),
        (["@..aA", "..B#.", "....b"], 6),
        (["@Aa"], -1),                    # key behind its own lock
        (["@a.A"], 1),                    # lock never needs opening
        (["a@.bAB"], 4),                  # must backtrack over the start
        (["@#a", "##.", "A.."], -1),      # walled in
        (["b.A@a.B"], 5),                 # fetch a, then return through lock A
    ]
    for grid, expected in cases:
        assert shortest_path_all_keys(grid) == expected, grid
        assert shortest_path_all_keys_dijkstra(grid) == expected, grid

    # Randomised cross-check of both approaches
    rng = random.Random(864)
    for _ in range(500):
        rows, cols = rng.randint(3, 6), rng.randint(3, 6)
        k = rng.randint(1, 3)
        cells = list("@" + "abc"[:k] + "ABC"[:k])
        cells += rng.choices(".#", weights=(3, 1), k=rows * cols - len(cells))
        rng.shuffle(cells)
        grid = ["".join(cells[r * cols:(r + 1) * cols]) for r in range(rows)]
        assert shortest_path_all_keys(grid) == shortest_path_all_keys_dijkstra(grid), grid

    print("All tests passed!")

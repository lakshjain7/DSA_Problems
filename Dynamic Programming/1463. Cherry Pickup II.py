"""
1463. Cherry Pickup II
Difficulty: Hard
Topics: Array, Dynamic Programming, Matrix

Problem:
You are given a rows x cols matrix `grid` representing a field of cherries
where grid[i][j] represents the number of cherries that you can collect from
the (i, j) cell.

You have two robots that can collect cherries for you:
- Robot #1 is located at the top-left corner (0, 0), and
- Robot #2 is located at the top-right corner (0, cols - 1).

Return the maximum number of cherries collected using both robots by
following the rules below:
- From a cell (i, j), robots can move to cell (i + 1, j - 1), (i + 1, j), or
  (i + 1, j + 1).
- When any robot passes through a cell, it picks up all cherries, and the
  cell becomes an empty cell.
- When both robots stay in the same cell, only one takes the cherries.
- Both robots cannot move outside of the grid at any moment.
- Both robots should reach the bottom row in grid.

Example 1:
    Input: grid = [[3,1,1],[2,5,1],[1,5,5],[2,1,1]]
    Output: 24
    Explanation: Robot 1 collects 3 + 2 + 5 + 2 = 12,
                 Robot 2 collects 1 + 5 + 5 + 1 = 12. Total = 24.

Example 2:
    Input: grid = [[1,0,0,0,0,0,1],[2,0,0,0,0,3,0],[2,0,9,0,0,0,0],
                   [0,3,0,5,4,0,0],[1,0,2,3,0,0,6]]
    Output: 28
    Explanation: Robot 1 collects 1 + 9 + 5 + 2 = 17,
                 Robot 2 collects 1 + 3 + 4 + 3 = 11. Total = 28.

Constraints:
    rows == grid.length
    cols == grid[i].length
    2 <= rows, cols <= 70
    0 <= grid[i][j] <= 100

Approach (3-D DP, row-by-row with rolling 2-D table):
    Both robots move down exactly one row per step, so they are always on the
    same row. The state is therefore (row, c1, c2) instead of two independent
    paths. Let dp[c1][c2] = max cherries collected from rows 0..r with robot 1
    ending at column c1 and robot 2 at c2.
        gain(r, c1, c2) = grid[r][c1] + (grid[r][c2] if c1 != c2 else 0)
        dp_r[c1][c2]    = gain + max over d1, d2 in {-1,0,1} of
                          dp_{r-1}[c1 - d1][c2 - d2]
    Unreachable states start at -inf; only (0, cols-1) is valid at row 0.
    Answer: max over the last row's table.

    Why it works: since both robots are always on the same row, the only way
    they can share a cell is to be at (r, c) at the same step, which the
    c1 != c2 check handles exactly. The 9 transitions enumerate every joint
    move, so the recurrence covers all path pairs (optimal substructure).

    Symmetry optimization: we can restrict to c1 <= c2 (swapping robots never
    changes the total), roughly halving the work.

Complexity:
    Time:  O(rows * cols^2 * 9)
    Space: O(cols^2) with the rolling table

Alternative: top-down memoized DFS on (r, c1, c2), same complexity, O(rows *
cols^2) memo.
"""
from functools import lru_cache
from typing import List


def cherry_pickup(grid: List[List[int]]) -> int:
    rows, cols = len(grid), len(grid[0])
    NEG = float("-inf")
    dp = [[NEG] * cols for _ in range(cols)]
    dp[0][cols - 1] = grid[0][0] + (grid[0][cols - 1] if cols > 1 else 0)

    for r in range(1, rows):
        new = [[NEG] * cols for _ in range(cols)]
        row = grid[r]
        for c1 in range(cols):
            for c2 in range(c1, cols):  # symmetry: c1 <= c2
                best = NEG
                for p1 in (c1 - 1, c1, c1 + 1):
                    if 0 <= p1 < cols:
                        prev_row = dp[p1]
                        for p2 in (c2 - 1, c2, c2 + 1):
                            if 0 <= p2 < cols:
                                a, b = (p1, p2) if p1 <= p2 else (p2, p1)
                                v = dp[a][b]
                                if v > best:
                                    best = v
                if best == NEG:
                    continue
                gain = row[c1] + (row[c2] if c1 != c2 else 0)
                new[c1][c2] = best + gain
        dp = new

    return int(max(max(r) for r in dp))


def cherry_pickup_memo(grid: List[List[int]]) -> int:
    """Alternative: top-down DFS with memoization."""
    rows, cols = len(grid), len(grid[0])

    @lru_cache(maxsize=None)
    def dfs(r: int, c1: int, c2: int) -> int:
        if not (0 <= c1 < cols and 0 <= c2 < cols):
            return -10**9
        gain = grid[r][c1] + (grid[r][c2] if c1 != c2 else 0)
        if r == rows - 1:
            return gain
        return gain + max(
            dfs(r + 1, c1 + d1, c2 + d2) for d1 in (-1, 0, 1) for d2 in (-1, 0, 1)
        )

    return dfs(0, 0, cols - 1)


def _brute(grid: List[List[int]]) -> int:
    rows, cols = len(grid), len(grid[0])
    best = 0

    def paths(r, c, acc):
        if r == rows - 1:
            yield acc + [c]
            return
        for d in (-1, 0, 1):
            if 0 <= c + d < cols:
                yield from paths(r + 1, c + d, acc + [c])

    p1s = list(paths(0, 0, []))
    p2s = list(paths(0, cols - 1, []))
    for a in p1s:
        for b in p2s:
            s = sum(grid[r][a[r]] + (grid[r][b[r]] if a[r] != b[r] else 0)
                    for r in range(rows))
            best = max(best, s)
    return best


if __name__ == "__main__":
    import random

    ex1 = [[3, 1, 1], [2, 5, 1], [1, 5, 5], [2, 1, 1]]
    ex2 = [[1, 0, 0, 0, 0, 0, 1], [2, 0, 0, 0, 0, 3, 0], [2, 0, 9, 0, 0, 0, 0],
           [0, 3, 0, 5, 4, 0, 0], [1, 0, 2, 3, 0, 0, 6]]
    for fn in (cherry_pickup, cherry_pickup_memo):
        assert fn(ex1) == 24
        assert fn(ex2) == 28
        assert fn([[1, 1], [1, 1]]) == 4                 # minimal 2x2
        assert fn([[0, 0], [0, 0]]) == 0                 # all zeros
        assert fn([[1, 0, 1], [0, 100, 0]]) == 102       # shared cell counted once
        assert fn([[100] * 70 for _ in range(70)]) == 14000  # max size

    random.seed(42)
    for _ in range(150):
        rows = random.randint(2, 5)
        cols = random.randint(2, 4)
        g = [[random.randint(0, 9) for _ in range(cols)] for _ in range(rows)]
        expected = _brute(g)
        assert cherry_pickup(g) == expected, g
        assert cherry_pickup_memo(g) == expected, g

    print("All tests passed for 1463. Cherry Pickup II")

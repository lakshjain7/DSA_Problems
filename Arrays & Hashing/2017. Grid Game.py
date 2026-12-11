"""
2017. Grid Game
Difficulty: Medium
Topics: Array, Matrix, Prefix Sum

Problem:
You are given a 0-indexed 2D array grid of size 2 x n, where grid[r][c]
represents the number of points at position (r, c) on the matrix. Two robots
are playing a game on this matrix.

Both robots initially start at (0, 0) and want to reach (1, n-1). Each robot
may only move to the right ((r, c) to (r, c + 1)) or down ((r, c) to
(r + 1, c)).

At the start of the game, the first robot moves from (0, 0) to (1, n-1),
collecting all the points from the cells on its path. For all cells (r, c)
traversed on the path, grid[r][c] is set to 0. Then, the second robot moves
from (0, 0) to (1, n-1), collecting the points on its path. Note that their
paths may intersect with one another.

The first robot wants to minimize the number of points collected by the second
robot. In contrast, the second robot wants to maximize the number of points it
collects. If both robots play optimally, return the number of points collected
by the second robot.

Example 1:
    Input: grid = [[2,5,4],[1,5,1]]
    Output: 4
Example 2:
    Input: grid = [[3,3,1],[8,5,2]]
    Output: 4
Example 3:
    Input: grid = [[1,3,1,15],[1,3,3,1]]
    Output: 7

Constraints:
    grid.length == 2
    n == grid[r].length
    1 <= n <= 5 * 10^4
    1 <= grid[r][c] <= 10^5

Approach (prefix sums over the turn column):
    Robot 1's path is fully determined by the column i where it goes down.
    After that, the only points left are:
      - top row to the right of i:  top_suffix = sum(grid[0][i+1:])
      - bottom row to the left of i: bottom_prefix = sum(grid[1][:i])
    Robot 2 can only collect ONE of these regions (it also turns down once,
    and the zeroed cells separate the two), so it takes
    max(top_suffix, bottom_prefix). Robot 1 picks i to minimize that.
    Sweep i left-to-right, maintaining both sums in O(1) per step.

    Note: greedily maximizing robot 1's own score is NOT optimal — the
    objective is the minimax over the two leftover regions.

Complexity:
    Time:  O(n)
    Space: O(1)

Alternative:
    Precompute explicit prefix arrays for both rows and evaluate each i —
    same O(n) time, O(n) space; shown below for clarity.
"""
from typing import List


class Solution:
    def gridGame(self, grid: List[List[int]]) -> int:
        top = sum(grid[0])
        bottom = 0
        best = float('inf')
        for i in range(len(grid[0])):
            top -= grid[0][i]                 # top_suffix now = sum(grid[0][i+1:])
            best = min(best, max(top, bottom))
            bottom += grid[1][i]              # bottom_prefix for next i
        return best

    def gridGamePrefix(self, grid: List[List[int]]) -> int:
        n = len(grid[0])
        p0 = [0] * (n + 1)
        p1 = [0] * (n + 1)
        for i in range(n):
            p0[i + 1] = p0[i] + grid[0][i]
            p1[i + 1] = p1[i] + grid[1][i]
        return min(max(p0[n] - p0[i + 1], p1[i]) for i in range(n))


if __name__ == "__main__":
    sol = Solution()
    cases = [
        ([[2, 5, 4], [1, 5, 1]], 4),
        ([[3, 3, 1], [8, 5, 2]], 4),
        ([[1, 3, 1, 15], [1, 3, 3, 1]], 7),
        ([[5], [7]], 0),                      # single column: nothing left
        ([[1, 1], [1, 1]], 1),
        ([[20, 3, 20, 17, 2, 12, 15, 17, 4, 15],
          [20, 10, 13, 14, 15, 5, 2, 3, 14, 3]], 63),
    ]
    for g, exp in cases:
        assert sol.gridGame(g) == exp, (g, sol.gridGame(g), exp)
        assert sol.gridGamePrefix(g) == exp

    # Large input: values up to 1e5 * 5e4 fit easily in Python ints
    big = [[10**5] * 50000, [10**5] * 50000]
    assert sol.gridGame(big) == sol.gridGamePrefix(big)
    print("All tests passed!")

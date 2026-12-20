"""
1140. Stone Game II
Difficulty: Medium
Topics: Array, Math, Dynamic Programming, Prefix Sum, Game Theory

Problem:
Alice and Bob continue their games with piles of stones. There are a number of
piles arranged in a row, and each pile has a positive integer number of stones
piles[i]. The objective of the game is to end with the most stones.

Alice and Bob take turns, with Alice starting first. Initially, M = 1.

On each player's turn, that player can take all the stones in the first X
remaining piles, where 1 <= X <= 2M. Then, we set M = max(M, X).

The game continues until all the stones have been taken.

Assuming Alice and Bob play optimally, return the maximum number of stones
Alice can get.

Example 1:
    Input: piles = [2,7,9,4,4]
    Output: 10
    Explanation: If Alice takes one pile at the beginning, Bob takes two piles,
    then Alice takes 2 piles again. Alice can get 2 + 4 + 4 = 10 piles in total.
    If Alice takes two piles at the beginning, then Bob can take all three piles
    left. In this case, Alice gets 2 + 7 = 9 piles in total. So we return 10
    since it's larger.

Example 2:
    Input: piles = [1,2,3,4,5,100]
    Output: 104

Constraints:
    1 <= piles.length <= 100
    1 <= piles[i] <= 10^4

Approach (suffix-sum DP / minimax):
    Let suffix[i] = total stones in piles[i:].
    Define dp(i, m) = max stones the player to move can collect from piles[i:]
    when the current M is m. Since the game is zero-sum over the remaining
    stones, whatever the current player does not get, the opponent gets:
        dp(i, m) = max over X in [1, 2m] of  suffix[i] - dp(i + X, max(m, X))
    Base case: if i + 2m >= n, the player simply takes everything: suffix[i].
    The answer is dp(0, 1).

    Why it works: taking X piles leaves the opponent in state (i+X, max(m,X)),
    where they will collect dp(i+X, ...) optimally; we get the rest of the
    suffix. Maximising over X is exactly optimal play.

Complexity:
    States: n * n (m never usefully exceeds n). Each state tries up to 2m moves.
    Time:  O(n^3)
    Space: O(n^2)

Alternative:
    Bottom-up tabulation over i from n-1 down to 0 (shown below), same
    complexity, no recursion.
"""
from functools import lru_cache
from typing import List


def stone_game_ii(piles: List[int]) -> int:
    n = len(piles)
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + piles[i]

    @lru_cache(maxsize=None)
    def dp(i: int, m: int) -> int:
        if i + 2 * m >= n:
            return suffix[i]
        best = 0
        for x in range(1, 2 * m + 1):
            best = max(best, suffix[i] - dp(i + x, max(m, x)))
        return best

    return dp(0, 1)


def stone_game_ii_bottom_up(piles: List[int]) -> int:
    n = len(piles)
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + piles[i]
    # dp[i][m] for m in 1..n
    dp = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for m in range(1, n + 1):
            if i + 2 * m >= n:
                dp[i][m] = suffix[i]
            else:
                dp[i][m] = max(
                    suffix[i] - dp[i + x][min(n, max(m, x))]
                    for x in range(1, 2 * m + 1)
                )
    return dp[0][1]


if __name__ == "__main__":
    for f in (stone_game_ii, stone_game_ii_bottom_up):
        assert f([2, 7, 9, 4, 4]) == 10
        assert f([1, 2, 3, 4, 5, 100]) == 104
        assert f([5]) == 5                 # single pile
        assert f([1, 1]) == 2              # Alice takes both (X <= 2)
        assert f([3, 3, 3]) == 6           # take 2, Bob gets 1
        assert f([10, 1, 1, 1]) == 11      # take 1 or 2; best 11
    # cross-check random cases
    import random
    for _ in range(200):
        arr = [random.randint(1, 50) for _ in range(random.randint(1, 15))]
        assert stone_game_ii(arr) == stone_game_ii_bottom_up(arr)
    print("All tests passed for 1140. Stone Game II")

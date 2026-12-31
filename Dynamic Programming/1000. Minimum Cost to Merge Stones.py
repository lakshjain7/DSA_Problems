"""
1000. Minimum Cost to Merge Stones
Difficulty: Hard
Topics: Array, Dynamic Programming, Prefix Sum

Problem:
There are n piles of stones arranged in a row. The ith pile has stones[i]
stones. A move consists of merging exactly k consecutive piles into one pile,
and the cost of this move is the total number of stones in these k piles.
Return the minimum cost to merge all piles of stones into one pile. If it is
impossible, return -1.

Example 1:
    Input: stones = [3,2,4,1], k = 2
    Output: 20
    Explanation: merge [3,2] for 5, [4,1] for 5, then [5,5] for 10.

Example 2:
    Input: stones = [3,2,4,1], k = 3
    Output: -1
    Explanation: after any merge 2 piles are left, and no move is possible.

Example 3:
    Input: stones = [3,5,1,2,6], k = 3
    Output: 25
    Explanation: merge [5,1,2] for 8, then [3,8,6] for 17.

Constraints:
    n == stones.length
    1 <= n <= 30
    1 <= stones[i] <= 100
    2 <= k <= 30

Approach (interval DP):
Each move removes k - 1 piles, so reaching one pile requires
(n - 1) % (k - 1) == 0; otherwise the answer is -1.

Let dp[i][j] be the minimum cost to merge stones[i..j] as far as possible,
down to (j - i) % (k - 1) + 1 piles.
  - Split at m, where stones[i..m] becomes exactly one pile (the leftmost final
    pile) and stones[m+1..j] becomes the rest. The left part can only become
    one pile if (m - i) % (k - 1) == 0, so m advances in steps of k - 1.
  - If (j - i) % (k - 1) == 0, the split leaves k piles in total, and one last
    merge joins them. It costs sum(stones[i..j]) whatever the split was.
Prefix sums give each range sum in O(1). Filling by increasing length ensures
both parts of a split are ready.

Complexity:
    Time:  O(n^3 / k)
    Space: O(n^2)

Alternative (memoized recursion with an explicit pile count):
cost(i, j, p) = minimum cost to turn stones[i..j] into exactly p piles.
For p = 1, first make k piles and then merge them; otherwise peel off the
leftmost pile. It is easier to derive but carries an extra dimension.
    Time: O(n^3), Space: O(n^2 * k)
"""

from functools import lru_cache
from itertools import accumulate
from math import inf
from typing import List


def merge_stones(stones: List[int], k: int) -> int:
    n = len(stones)
    if (n - 1) % (k - 1) != 0:
        return -1

    prefix = [0, *accumulate(stones)]
    dp = [[0] * n for _ in range(n)]
    # Ranges shorter than k cannot be merged at all, so their cost stays 0.
    for length in range(k, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            dp[i][j] = min(dp[i][m] + dp[m + 1][j] for m in range(i, j, k - 1))
            if (length - 1) % (k - 1) == 0:
                dp[i][j] += prefix[j + 1] - prefix[i]
    return dp[0][n - 1]


def merge_stones_memo(stones: List[int], k: int) -> int:
    n = len(stones)
    if (n - 1) % (k - 1) != 0:
        return -1

    prefix = [0, *accumulate(stones)]

    @lru_cache(maxsize=None)
    def cost(i: int, j: int, piles: int) -> float:
        length = j - i + 1
        if length < piles:
            return inf
        if length == piles:
            return 0
        if piles == 1:
            return cost(i, j, k) + prefix[j + 1] - prefix[i]
        return min(
            cost(i, m, 1) + cost(m + 1, j, piles - 1) for m in range(i, j, k - 1)
        )

    return int(cost(0, n - 1, 1))


if __name__ == "__main__":
    import random

    cases = [
        ([3, 2, 4, 1], 2, 20),
        ([3, 2, 4, 1], 3, -1),
        ([3, 5, 1, 2, 6], 3, 25),
        ([5], 2, 0),
        ([5], 30, 0),
        ([1, 2], 2, 3),
        ([1, 2], 3, -1),
        ([1, 2, 3], 3, 6),
        ([1] * 30, 30, 30),
        ([1, 1, 1, 1], 2, 8),
    ]
    for solve in (merge_stones, merge_stones_memo):
        for stones, k, expected in cases:
            assert solve(stones, k) == expected, (solve.__name__, stones, k)

    # Cross-check both solutions against trying every sequence of moves.
    @lru_cache(maxsize=None)
    def brute(piles: tuple, k: int) -> float:
        if len(piles) == 1:
            return 0
        return min(
            (
                sum(piles[i : i + k])
                + brute(piles[:i] + (sum(piles[i : i + k]),) + piles[i + k :], k)
                for i in range(len(piles) - k + 1)
            ),
            default=inf,
        )

    rng = random.Random(1000)
    for _ in range(200):
        stones = [rng.randint(1, 20) for _ in range(rng.randint(1, 8))]
        k = rng.randint(2, 5)
        best = brute(tuple(stones), k)
        expected = -1 if best == inf else best
        assert merge_stones(stones, k) == expected, (stones, k)
        assert merge_stones_memo(stones, k) == expected, (stones, k)

    print("All tests passed!")

"""
1049. Last Stone Weight II
Difficulty: Medium
Topics: Array, Dynamic Programming, 0/1 Knapsack, Subset Sum

Problem:
You are given an array of integers `stones` where stones[i] is the weight of
the i-th stone.

We are playing a game with the stones. On each turn, we choose any two stones
and smash them together. Suppose the stones have weights x and y with x <= y.
The result of this smash is:
  - If x == y, both stones are destroyed, and
  - If x != y, the stone of weight x is destroyed, and the stone of weight y
    has new weight y - x.

At the end of the game, there is at most one stone left.
Return the smallest possible weight of the left stone. If there are no stones
left, return 0.

Example 1:
  Input: stones = [2,7,4,1,8,1]
  Output: 1
  Explanation:
    Combine 2 and 4 -> 2, array becomes [2,7,1,8,1]
    Combine 7 and 8 -> 1, array becomes [2,1,1,1]
    Combine 2 and 1 -> 1, array becomes [1,1,1]
    Combine 1 and 1 -> 0, array becomes [1]

Example 2:
  Input: stones = [31,26,33,21,40]
  Output: 5

Constraints:
  1 <= stones.length <= 30
  1 <= stones[i] <= 100

Approach (Subset-sum knapsack):
  Every sequence of smashes ends up assigning each stone a + or - sign: the
  final weight is |sum(P) - sum(N)| for some partition of stones into P and N,
  and conversely every partition is achievable. So the task reduces to
  splitting the stones into two groups whose sums are as close as possible.

  Let total = sum(stones). If one group sums to s (s <= total // 2), the answer
  is total - 2*s. We want the largest reachable subset sum s <= total // 2.
  A boolean (or bitset) DP over subset sums finds every reachable sum: iterate
  stones, and for each stone update reachable sums from high to low so each
  stone is used at most once (classic 0/1 knapsack).

Complexity:
  Time:  O(n * total)  -- n <= 30, total <= 3000, so at most ~45k updates
  Space: O(total)      -- 1-D reachability array

Alternative:
  Python big-integer bitset: bits |= bits << w for each stone; bit k set means
  sum k is reachable. Same complexity but word-parallel, so very fast.
"""
from typing import List


def lastStoneWeightII(stones: List[int]) -> int:
    total = sum(stones)
    half = total // 2
    dp = [False] * (half + 1)
    dp[0] = True
    for w in stones:
        for s in range(half, w - 1, -1):   # descending -> each stone used once
            if dp[s - w]:
                dp[s] = True
    best = max(s for s in range(half + 1) if dp[s])
    return total - 2 * best


def lastStoneWeightII_bitset(stones: List[int]) -> int:
    total = sum(stones)
    bits = 1
    for w in stones:
        bits |= bits << w
    half = total // 2
    mask = (1 << (half + 1)) - 1
    best = (bits & mask).bit_length() - 1   # highest reachable sum <= half
    return total - 2 * best


if __name__ == "__main__":
    for fn in (lastStoneWeightII, lastStoneWeightII_bitset):
        assert fn([2, 7, 4, 1, 8, 1]) == 1
        assert fn([31, 26, 33, 21, 40]) == 5
        assert fn([1]) == 1                 # single stone survives
        assert fn([5, 5]) == 0              # perfect cancel
        assert fn([1, 2]) == 1
        assert fn([100] * 30) == 0          # even count of equal stones
        assert fn([100] * 29) == 100        # odd count of equal stones
        assert fn([1, 1, 4, 2, 2]) == 0     # 1+4 = 1+2+2
        assert fn([3, 9, 7, 3]) == 2        # {3,7} vs {9,3}
    print("All tests passed for 1049. Last Stone Weight II")

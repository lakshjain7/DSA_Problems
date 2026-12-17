"""
714. Best Time to Buy and Sell Stock with Transaction Fee
Difficulty: Medium
Topics: Array, Dynamic Programming, Greedy

Problem:
You are given an array prices where prices[i] is the price of a given stock on
the ith day, and an integer fee representing a transaction fee.

Find the maximum profit you can achieve. You may complete as many transactions
as you like, but you need to pay the transaction fee for each transaction.

Note:
    - You may not engage in multiple transactions simultaneously (i.e., you
      must sell the stock before you buy again).
    - The transaction fee is only charged once for each stock purchase and sale.

Example 1:
    Input: prices = [1,3,2,8,4,9], fee = 2
    Output: 8
    Explanation: Buy at 1, sell at 8, buy at 4, sell at 9.
                 ((8 - 1) - 2) + ((9 - 4) - 2) = 8.

Example 2:
    Input: prices = [1,3,7,5,10,3], fee = 3
    Output: 6

Constraints:
    - 1 <= prices.length <= 5 * 10^4
    - 1 <= prices[i] < 5 * 10^4
    - 0 <= fee < 5 * 10^4

Approach (state-machine DP):
    At the end of each day we are in one of two states:
        cash - best profit while NOT holding a share
        hold - best profit while holding a share
    Transitions for price p:
        cash' = max(cash, hold + p - fee)   # stay, or sell today (pay fee)
        hold' = max(hold, cash - p)         # stay, or buy today
    Using the old `cash` in hold' vs the new one makes no difference: buying
    and selling on the same day only loses the fee, so it is never chosen
    by the max. That lets us update in place with O(1) memory.
    Answer: cash at the end (never better to finish holding).

Complexity:
    Time:  O(n)
    Space: O(1)

Alternative:
    Top-down memoised recursion over (day, holding) - same recurrence,
    O(n) time and O(n) space. Implemented as `max_profit_memo`.
"""

from functools import lru_cache
from typing import List


def max_profit(prices: List[int], fee: int) -> int:
    cash, hold = 0, -prices[0]
    for p in prices[1:]:
        cash = max(cash, hold + p - fee)
        hold = max(hold, cash - p)
    return cash


def max_profit_memo(prices: List[int], fee: int) -> int:
    n = len(prices)

    @lru_cache(maxsize=None)
    def dp(i: int, holding: bool) -> int:
        if i == n:
            return 0
        skip = dp(i + 1, holding)
        if holding:
            act = prices[i] - fee + dp(i + 1, False)
        else:
            act = -prices[i] + dp(i + 1, True)
        return max(skip, act)

    return dp(0, False)


if __name__ == "__main__":
    for fn in (max_profit, max_profit_memo):
        assert fn([1, 3, 2, 8, 4, 9], 2) == 8
        assert fn([1, 3, 7, 5, 10, 3], 3) == 6
        assert fn([5], 0) == 0                     # single day
        assert fn([5, 4, 3, 2, 1], 0) == 0         # strictly falling
        assert fn([1, 2, 3, 4, 5], 0) == 4         # no fee: sum of rises
        assert fn([1, 2, 3, 4, 5], 1) == 3         # one long trade best
        assert fn([1, 5, 1, 5], 10) == 0           # fee kills every trade
        assert fn([1, 4, 2, 5], 1) == 4            # two trades: 2 + 2

    # Cross-check on random inputs
    import random
    random.seed(714)
    for _ in range(300):
        arr = [random.randint(1, 20) for _ in range(random.randint(1, 12))]
        f = random.randint(0, 5)
        assert max_profit(arr, f) == max_profit_memo(arr, f)

    print("All tests passed!")

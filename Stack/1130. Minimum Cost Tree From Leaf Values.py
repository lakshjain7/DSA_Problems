"""
1130. Minimum Cost Tree From Leaf Values
Difficulty: Medium
Topics: Array, Stack, Monotonic Stack, Greedy, Dynamic Programming

Problem
-------
Given an array arr of positive integers, consider all binary trees such that:
    - Each node has either 0 or 2 children.
    - The values of arr are the leaf values, in inorder traversal order.
    - The value of each non-leaf node is the product of the largest leaf value
      in its left subtree and the largest leaf value in its right subtree.
Return the smallest possible sum of the values of all non-leaf nodes. The
answer is guaranteed to fit in a 32-bit integer.

Example 1:
    Input:  arr = [6,2,4]
    Output: 32
    Explanation: ((6,2),4) costs 12 + 24 = 36, while (6,(2,4)) costs
                 8 + 24 = 32, which is smaller.

Example 2:
    Input:  arr = [4,11]
    Output: 44

Constraints:
    - 2 <= arr.length <= 40
    - 1 <= arr[i] <= 15
    - The answer fits in a 32-bit signed integer.

Approach (monotonic decreasing stack)
-------------------------------------
Building the tree is the same as repeatedly merging two adjacent values a and
b: we pay a * b and only max(a, b) survives. So every value except the overall
maximum is removed exactly once, and removing x costs x times some value that
is at least as large as x.

The cheapest way to remove x is to pair it with the smaller of its nearest
greater-or-equal neighbours on the left and right. This is always achievable by
removing small values first.

A decreasing stack finds both neighbours. When a new value arrives, every
stack top that is <= value gets popped: its left neighbour is the new stack
top and its right neighbour is value, so we pay top * min(left, value). Values
left over at the end are decreasing, so each merges with the one before it.
An infinite sentinel at the bottom avoids empty-stack checks.

Complexity
----------
Monotonic stack: Time O(n) (each value is pushed and popped at most once), Space O(n)
Interval DP:     Time O(n^3), Space O(n^2)
"""

from functools import lru_cache
from typing import List


def mct_from_leaf_values(arr: List[int]) -> int:
    """Monotonic stack: O(n) time, O(n) space."""
    total = 0
    stack: List[float] = [float("inf")]  # sentinel, never popped

    for value in arr:
        while stack[-1] <= value:
            smaller = stack.pop()
            total += smaller * min(stack[-1], value)
        stack.append(value)

    # The remaining values are strictly decreasing: merge from the right.
    while len(stack) > 2:
        total += stack.pop() * stack[-1]

    return int(total)


def mct_from_leaf_values_dp(arr: List[int]) -> int:
    """Alternative: interval DP that tries every split point of arr[i..j]."""
    n = len(arr)

    # largest[i][j] = max(arr[i..j])
    largest = [[0] * n for _ in range(n)]
    for i in range(n):
        running = 0
        for j in range(i, n):
            running = max(running, arr[j])
            largest[i][j] = running

    @lru_cache(maxsize=None)
    def cost(i: int, j: int) -> int:
        if i == j:
            return 0  # a single leaf has no internal node
        return min(
            cost(i, k) + cost(k + 1, j) + largest[i][k] * largest[k + 1][j]
            for k in range(i, j)
        )

    return cost(0, n - 1)


if __name__ == "__main__":
    import random

    cases = [
        ([6, 2, 4], 32),
        ([4, 11], 44),
        ([1, 1], 1),  # minimum size, equal values
        ([3, 3, 3], 18),  # duplicates
        ([1, 2, 3, 4], 20),  # increasing: 2 + 6 + 12
        ([4, 3, 2, 1], 20),  # decreasing: mirror image
        ([15, 1, 15], 240),  # valley: 15 + 225
        ([6, 2, 4, 1, 5], 62),  # mixed: 2*4 + 1*4 + 4*5 + 5*6
    ]
    for solve in (mct_from_leaf_values, mct_from_leaf_values_dp):
        for arr, expected in cases:
            assert solve(arr) == expected, (solve.__name__, arr, solve(arr))

    # The greedy stack must agree with the exhaustive DP.
    rng = random.Random(1130)
    for _ in range(300):
        arr = [rng.randint(1, 15) for _ in range(rng.randint(2, 12))]
        assert mct_from_leaf_values(arr) == mct_from_leaf_values_dp(arr), arr

    print("All tests passed!")

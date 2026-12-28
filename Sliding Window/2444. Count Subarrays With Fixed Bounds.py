"""
2444. Count Subarrays With Fixed Bounds
Difficulty: Hard
Topics: Array, Sliding Window, Queue, Monotonic Queue

Problem
-------
You are given an integer array `nums` and two integers `minK` and `maxK`.

A fixed-bound subarray of nums is a contiguous, non-empty subarray where
    - the minimum value equals minK, and
    - the maximum value equals maxK.

Return the number of fixed-bound subarrays.

Example 1:
    Input:  nums = [1,3,5,2,7,5], minK = 1, maxK = 5
    Output: 2
    Explanation: The subarrays are [1,3,5] and [1,3,5,2].

Example 2:
    Input:  nums = [1,1,1,1], minK = 1, maxK = 1
    Output: 10
    Explanation: Every subarray qualifies, and there are 10 of them.

Constraints:
    2 <= nums.length <= 10^5
    1 <= nums[i], minK, maxK <= 10^6

Approach: one pass tracking three indices
-----------------------------------------
Count the valid subarrays ending at each index i. Keep the latest index of
    - last_bad: a value outside [minK, maxK], which no valid subarray contains
    - last_min: a value equal to minK
    - last_max: a value equal to maxK

A subarray [start, i] is valid exactly when start > last_bad (all values in
range) and start <= min(last_min, last_max) (both bounds are present). So index
i contributes max(0, min(last_min, last_max) - last_bad).

Every subarray has exactly one right end, so summing over i counts each valid
subarray once.

Complexity
----------
Time:  O(n), constant work per element.
Space: O(1).

Alternative: inclusion-exclusion
--------------------------------
Let count(lo, hi) be the number of subarrays with all values in [lo, hi].
Remove those that miss minK or miss maxK, then add back those missing both:

    count(minK, maxK) - count(minK + 1, maxK)
        - count(minK, maxK - 1) + count(minK + 1, maxK - 1)

Each count is a linear scan over run lengths: O(n) time, O(1) space.
"""

from typing import List


def count_subarrays(nums: List[int], min_k: int, max_k: int) -> int:
    """One pass, counting valid start positions for each right end."""
    last_bad = last_min = last_max = -1
    total = 0

    for i, value in enumerate(nums):
        if value < min_k or value > max_k:
            last_bad = i
        # Two separate ifs: the same value is both bounds when min_k == max_k.
        if value == min_k:
            last_min = i
        if value == max_k:
            last_max = i
        total += max(0, min(last_min, last_max) - last_bad)

    return total


def count_subarrays_inclusion_exclusion(
    nums: List[int], min_k: int, max_k: int
) -> int:
    """Alternative: combine counts of subarrays bounded by value ranges."""

    def count(lo: int, hi: int) -> int:
        total = run = 0
        for value in nums:
            run = run + 1 if lo <= value <= hi else 0
            total += run
        return total

    return (
        count(min_k, max_k)
        - count(min_k + 1, max_k)
        - count(min_k, max_k - 1)
        + count(min_k + 1, max_k - 1)
    )


if __name__ == "__main__":
    n = 100_000
    cases = [
        ([1, 3, 5, 2, 7, 5], 1, 5, 2),
        ([1, 1, 1, 1], 1, 1, 10),
        ([1, 5], 1, 5, 1),
        ([5, 1], 1, 5, 1),
        ([2, 3, 4], 1, 5, 0),  # neither bound present
        ([1, 2, 3], 1, 5, 0),  # maxK missing
        ([1, 9, 5], 1, 5, 0),  # bounds separated by a bad value
        ([1, 5], 5, 1, 0),  # minK > maxK can never be satisfied
        ([1, 5, 1], 1, 5, 3),
        ([1, 5, 9, 5, 1], 1, 5, 2),
        ([7] * n, 7, 7, n * (n + 1) // 2),
    ]
    for solve in (count_subarrays, count_subarrays_inclusion_exclusion):
        for nums, low, high, expected in cases:
            assert solve(nums, low, high) == expected, (solve.__name__, low, high)

    print("All tests passed for 2444. Count Subarrays With Fixed Bounds")

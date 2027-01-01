"""
334. Increasing Triplet Subsequence
Difficulty: Medium
Topics: Array, Greedy

Problem
-------
Given an integer array nums, return True if there exists a triple of indices
(i, j, k) such that i < j < k and nums[i] < nums[j] < nums[k]. If no such
indices exist, return False.

Example 1:
    Input: nums = [1,2,3,4,5]
    Output: True
    Explanation: Any triplet where i < j < k is valid.

Example 2:
    Input: nums = [5,4,3,2,1]
    Output: False
    Explanation: No increasing triplet exists.

Example 3:
    Input: nums = [2,1,5,0,4,6]
    Output: True
    Explanation: Indices (1, 4, 5) work because 1 < 4 < 6.

Constraints:
    1 <= nums.length <= 5 * 10^5
    -2^31 <= nums[i] <= 2^31 - 1

Follow up: Could you solve it in O(n) time and O(1) space?

Approach (greedy, two thresholds)
---------------------------------
Scan once, maintaining:
    first  = the smallest value seen so far
    second = the smallest value that has some smaller value before it

For each x:
    x <= first   -> x is a better start, so first = x
    x <= second  -> x is a better middle, so second = x
    otherwise    -> x > second, which completes a triplet

Why it works: first may be overwritten by a value that appears AFTER second,
so (first, second) is not always a real pair in index order. That is fine:
second was only ever set because a smaller value preceded it, and that fact
never stops being true. Hence x > second always proves a triplet exists.
Conversely, keeping second as small as possible means no triplet is missed.
Using <= rather than < keeps duplicates from counting as increasing.

Complexity
----------
Time:  O(n), a single pass
Space: O(1)

Alternative (prefix minimum / suffix maximum)
---------------------------------------------
Index j is a valid middle iff min(nums[:j]) < nums[j] < max(nums[j+1:]).
Precompute the suffix maxima and carry the prefix minimum along.
Time O(n), space O(n). Easier to justify, but uses extra memory.
"""

from itertools import combinations, product
from typing import List


def increasing_triplet(nums: List[int]) -> bool:
    """Greedy two-threshold scan: O(n) time, O(1) space."""
    first = second = float("inf")
    for x in nums:
        if x <= first:
            first = x
        elif x <= second:
            second = x
        else:
            return True
    return False


def increasing_triplet_prefix_suffix(nums: List[int]) -> bool:
    """Prefix minimum and suffix maximum: O(n) time, O(n) space."""
    n = len(nums)
    if n < 3:
        return False

    suffix_max = nums[:]  # suffix_max[i] = max(nums[i:])
    for i in range(n - 2, -1, -1):
        suffix_max[i] = max(suffix_max[i], suffix_max[i + 1])

    prefix_min = nums[0]
    for j in range(1, n - 1):
        if prefix_min < nums[j] < suffix_max[j + 1]:
            return True
        prefix_min = min(prefix_min, nums[j])
    return False


if __name__ == "__main__":
    cases = [
        ([1, 2, 3, 4, 5], True),
        ([5, 4, 3, 2, 1], False),
        ([2, 1, 5, 0, 4, 6], True),
        ([1], False),                        # too short
        ([1, 2], False),                     # too short
        ([1, 1, 1, 1], False),               # duplicates are not increasing
        ([1, 2, 2, 1], False),
        ([20, 100, 10, 12, 5, 13], True),    # 10 < 12 < 13
        ([2, 5, 1, 6], True),                # first is overwritten after second
        ([-(2**31), 0, 2**31 - 1], True),    # value extremes
    ]
    for solve in (increasing_triplet, increasing_triplet_prefix_suffix):
        for nums, expected in cases:
            assert solve(nums) is expected, (solve.__name__, nums)

    # Exhaustive comparison with brute force on all small arrays.
    for n in range(1, 7):
        for arr in product(range(4), repeat=n):
            brute = any(a < b < c for a, b, c in combinations(arr, 3))
            assert increasing_triplet(list(arr)) is brute
            assert increasing_triplet_prefix_suffix(list(arr)) is brute

    print("All tests passed for 334. Increasing Triplet Subsequence")

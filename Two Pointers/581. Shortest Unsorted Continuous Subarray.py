"""
581. Shortest Unsorted Continuous Subarray
Difficulty: Medium
Topics: Array, Two Pointers, Greedy, Sorting, Monotonic Stack

Problem
-------
Given an integer array nums, find one continuous subarray such that sorting
only that subarray in non-decreasing order makes the whole array sorted in
non-decreasing order. Return the length of the shortest such subarray
(0 if the array is already sorted).

Example 1:
    Input:  nums = [2, 6, 4, 8, 10, 9, 15]
    Output: 5
    Explanation: Sorting [6, 4, 8, 10, 9] sorts the whole array.

Example 2:
    Input:  nums = [1, 2, 3, 4]
    Output: 0

Example 3:
    Input:  nums = [1]
    Output: 0

Constraints:
    1 <= nums.length <= 10^4
    -10^5 <= nums[i] <= 10^5

Follow-up: can you solve it in O(n) time?

Approach (two opposite scans)
-----------------------------
An element is already in its final position only if nothing before it is
larger and nothing after it is smaller.

* Scan left -> right keeping the maximum so far. If nums[i] < max, a larger
  value sits before i, so i must be inside the subarray. The LAST such i is
  the right boundary.
* Scan right -> left keeping the minimum so far. If nums[i] > min, a smaller
  value sits after i, so i must be inside the subarray. The LAST such i seen
  (the leftmost) is the left boundary.

Every misplaced index lies within these boundaries, and both boundaries are
themselves misplaced, so the subarray is both sufficient and minimal. Strict
comparisons keep equal elements from widening it.

Complexity
----------
Time:  O(n), two linear scans (done in one loop)
Space: O(1)

Alternative (compare with a sorted copy)
----------------------------------------
Sort a copy; the first and last positions where it differs from nums are the
boundaries. Simpler, but O(n log n) time and O(n) space.
"""

from typing import List


def find_unsorted_subarray(nums: List[int]) -> int:
    n = len(nums)
    left, right = 0, -1  # gives length 0 when nothing is misplaced
    max_so_far, min_so_far = nums[0], nums[-1]

    for i in range(n):
        if nums[i] < max_so_far:
            right = i
        else:
            max_so_far = nums[i]

        j = n - 1 - i
        if nums[j] > min_so_far:
            left = j
        else:
            min_so_far = nums[j]

    return right - left + 1


def find_unsorted_subarray_sorting(nums: List[int]) -> int:
    """Alternative: two pointers against a sorted copy."""
    target = sorted(nums)
    left, right = 0, len(nums) - 1
    while left <= right and nums[left] == target[left]:
        left += 1
    while right >= left and nums[right] == target[right]:
        right -= 1
    return right - left + 1


if __name__ == "__main__":
    import random

    cases = [
        ([2, 6, 4, 8, 10, 9, 15], 5),
        ([1, 2, 3, 4], 0),
        ([1], 0),
        ([2, 1], 2),
        ([5, 4, 3, 2, 1], 5),        # fully reversed
        ([1, 3, 2, 2, 2], 4),        # duplicates at the right boundary
        ([2, 2, 2], 0),              # all equal
        ([1, 2, 3, 0], 4),           # small value at the end
        ([9, 1, 2, 3], 4),           # large value at the start
        ([-3, -1, -2, 0], 2),        # negatives
    ]
    for nums, expected in cases:
        assert find_unsorted_subarray(nums) == expected, nums
        assert find_unsorted_subarray_sorting(nums) == expected, nums

    # Randomised cross-check of both approaches
    rng = random.Random(581)
    for _ in range(1000):
        arr = [rng.randint(-5, 5) for _ in range(rng.randint(1, 10))]
        assert find_unsorted_subarray(arr) == find_unsorted_subarray_sorting(arr), arr

    print("All tests passed!")

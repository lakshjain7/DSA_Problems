"""
2563. Count the Number of Fair Pairs
Difficulty: Medium
Topics: Array, Two Pointers, Binary Search, Sorting

Problem
-------
Given a 0-indexed integer array nums of size n and two integers lower and
upper, return how many pairs (i, j) are fair. A pair is fair when:
    * 0 <= i < j < n, and
    * lower <= nums[i] + nums[j] <= upper

Example 1:
    Input:  nums = [0,1,7,4,4,5], lower = 3, upper = 6
    Output: 6
    Explanation: the fair pairs are (0,3), (0,4), (0,5), (1,3), (1,4), (1,5).

Example 2:
    Input:  nums = [1,7,9,2,5], lower = 11, upper = 11
    Output: 1
    Explanation: the only fair pair is (2,3), since 9 + 2 = 11.

Constraints
-----------
    * 1 <= nums.length <= 10^5
    * -10^9 <= nums[i] <= 10^9
    * -10^9 <= lower <= upper <= 10^9

Approach: sort + two pointers
-----------------------------
Addition is commutative, so the condition i < j only says "count each
unordered pair once". Sorting therefore does not change the answer.

Turn the range condition into two one-sided counts:
    pairs in [lower, upper] = pairs(sum <= upper) - pairs(sum <= lower - 1)

To count pairs with sum <= limit in a sorted array, start with left = 0 and
right = n - 1:
    * If nums[left] + nums[right] <= limit, then left also works with every
      index in (left, right], because those values are no larger than
      nums[right]. Add right - left and advance left.
    * Otherwise nums[right] is too large even for the smallest remaining
      value, so it belongs to no further valid pair. Decrement right.

Complexity
----------
    Time:  O(n log n) for sorting; each count is O(n).
    Space: O(n) for the sorted copy.
"""

from bisect import bisect_left, bisect_right
from typing import List


def count_fair_pairs(nums: List[int], lower: int, upper: int) -> int:
    """Sort once, then take the difference of two two-pointer counts."""
    ordered = sorted(nums)

    def pairs_at_most(limit: int) -> int:
        left, right = 0, len(ordered) - 1
        count = 0
        while left < right:
            if ordered[left] + ordered[right] <= limit:
                count += right - left
                left += 1
            else:
                right -= 1
        return count

    return pairs_at_most(upper) - pairs_at_most(lower - 1)


def count_fair_pairs_binary_search(nums: List[int], lower: int, upper: int) -> int:
    """
    Alternative: for each element, binary search the suffix after it for
    partners in [lower - x, upper - x].
    Time O(n log n), space O(n).
    """
    ordered = sorted(nums)
    count = 0
    for i, x in enumerate(ordered):
        first = bisect_left(ordered, lower - x, i + 1)
        last = bisect_right(ordered, upper - x, i + 1)
        count += last - first
    return count


if __name__ == "__main__":
    import random

    def brute_force(nums: List[int], lower: int, upper: int) -> int:
        n = len(nums)
        return sum(
            lower <= nums[i] + nums[j] <= upper
            for i in range(n)
            for j in range(i + 1, n)
        )

    cases = [
        ([0, 1, 7, 4, 4, 5], 3, 6, 6),
        ([1, 7, 9, 2, 5], 11, 11, 1),
        ([5], 0, 10, 0),                     # a single element has no pairs
        ([0, 0, 0, 0], 0, 0, 6),             # all duplicates: C(4, 2)
        ([-3, -1, 2, 4], -4, 1, 4),          # negative values
        ([1, 2, 3], 100, 200, 0),            # nothing in range
        ([10**9, 10**9, -10**9], 0, 0, 2),   # extreme values
    ]
    for solve in (count_fair_pairs, count_fair_pairs_binary_search):
        for nums, lower, upper, expected in cases:
            assert solve(nums, lower, upper) == expected, (solve.__name__, nums)

    rng = random.Random(2563)
    for _ in range(500):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 12))]
        lower = rng.randint(-20, 20)
        upper = rng.randint(lower, 20)
        expected = brute_force(nums, lower, upper)
        assert count_fair_pairs(nums, lower, upper) == expected
        assert count_fair_pairs_binary_search(nums, lower, upper) == expected

    print("All tests passed!")

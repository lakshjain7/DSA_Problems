"""
2009. Minimum Number of Operations to Make Array Continuous
Difficulty: Hard
Topics: Array, Hash Table, Binary Search, Sliding Window

Problem:
You are given an integer array nums. In one operation, you can replace any
element in nums with any integer.

nums is considered continuous if both of the following conditions are
fulfilled:
    - All elements in nums are unique.
    - The difference between the maximum element and the minimum element in
      nums equals nums.length - 1.

For example, nums = [4, 2, 5, 3] is continuous, but nums = [1, 2, 3, 5, 6] is
not continuous.

Return the minimum number of operations to make nums continuous.

Example 1:
    Input: nums = [4,2,5,3]
    Output: 0
    Explanation: nums is already continuous.

Example 2:
    Input: nums = [1,2,3,5,6]
    Output: 1
    Explanation: One possible solution is to change the last element to 4.
    The resulting array is [1,2,3,5,4], which is continuous.

Example 3:
    Input: nums = [1,10,100,1000]
    Output: 3
    Explanation: One possible solution is to change the second element to 2,
    the third to 3, and the fourth to 4. The result [1,2,3,4] is continuous.

Constraints:
    1 <= nums.length <= 10^5
    1 <= nums[i] <= 10^9

Approach (dedupe + sort + sliding window):
    The final array is some range [L, L + n - 1] of n consecutive integers.
    Every original element that is already inside that range AND is distinct
    can be kept; everything else must be replaced. So
        answer = n - max(#distinct values inside some window of width n - 1).

    It suffices to try windows whose left end L is one of the existing distinct
    values (shifting a window right until its left edge hits a value never
    loses kept elements). Sort the unique values `u`; for each left index i,
    advance a right pointer j while u[j] <= u[i] + n - 1. Then j - i values
    are kept. Since u[i] only increases, j never moves backward — classic
    two-pointer sliding window.

    Key subtlety: the window width uses the ORIGINAL length n (duplicates
    still occupy slots and must be replaced), not len(u).

Complexity:
    Time:  O(n log n) - sorting dominates; the window sweep is O(n).
    Space: O(n) - the deduplicated sorted array.
"""
from bisect import bisect_right
from typing import List


class Solution:
    def minOperations(self, nums: List[int]) -> int:
        n = len(nums)
        u = sorted(set(nums))
        best_keep = 0
        j = 0
        for i, lo in enumerate(u):
            hi = lo + n - 1
            while j < len(u) and u[j] <= hi:
                j += 1
            best_keep = max(best_keep, j - i)
        return n - best_keep


class SolutionBinarySearch:
    """
    Alternative: for each unique value as the window's left edge, binary
    search for the first unique value > left + n - 1. O(n log n) as well,
    slightly simpler to write but with a log factor in the sweep.
    """

    def minOperations(self, nums: List[int]) -> int:
        n = len(nums)
        u = sorted(set(nums))
        best_keep = 0
        for i, lo in enumerate(u):
            j = bisect_right(u, lo + n - 1)
            best_keep = max(best_keep, j - i)
        return n - best_keep


def brute(nums: List[int]) -> int:
    n = len(nums)
    s = set(nums)
    best = 0
    for lo in range(min(nums) - n, max(nums) + 1):
        best = max(best, sum(1 for v in s if lo <= v <= lo + n - 1))
    return n - best


if __name__ == "__main__":
    import random

    for sol in (Solution(), SolutionBinarySearch()):
        assert sol.minOperations([4, 2, 5, 3]) == 0
        assert sol.minOperations([1, 2, 3, 5, 6]) == 1
        assert sol.minOperations([1, 10, 100, 1000]) == 3
        assert sol.minOperations([42]) == 0                    # single element
        assert sol.minOperations([7, 7, 7, 7]) == 3            # all duplicates
        assert sol.minOperations([1, 2, 2, 3]) == 1            # dup inside range
        assert sol.minOperations([8, 5, 9, 9, 8, 4]) == 2
        assert sol.minOperations([1, 10**9]) == 1              # huge gap
        for _ in range(400):
            arr = [random.randint(1, 15) for _ in range(random.randint(1, 10))]
            assert sol.minOperations(arr) == brute(arr), arr

    print("All tests passed!")

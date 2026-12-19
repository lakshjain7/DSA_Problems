"""
962. Maximum Width Ramp
Difficulty: Medium
Topics: Array, Stack, Monotonic Stack, Two Pointers

Problem:
A ramp in an integer array nums is a pair (i, j) for which i < j and
nums[i] <= nums[j]. The width of such a ramp is j - i.

Given an integer array nums, return the maximum width of a ramp in nums. If
there is no ramp in nums, return 0.

Example 1:
    Input: nums = [6,0,8,2,1,5]
    Output: 4
    Explanation: The maximum width ramp is achieved at (i, j) = (1, 5):
    nums[1] = 0 and nums[5] = 5.

Example 2:
    Input: nums = [9,8,1,0,1,9,4,0,4,1]
    Output: 7
    Explanation: The maximum width ramp is achieved at (i, j) = (2, 9):
    nums[2] = 1 and nums[9] = 1.

Constraints:
    2 <= nums.length <= 5 * 10^4
    0 <= nums[i] <= 5 * 10^4

Approach (Monotonic decreasing stack, two passes):
    Only some indices can ever be the best left endpoint: index i is useful
    only if nums[i] is smaller than every value before it (otherwise an
    earlier, smaller-or-equal value gives a wider ramp). Those "prefix minima"
    form a strictly decreasing sequence; push their indices onto a stack.

    Then scan j from right to left. While the stack top value <= nums[j],
    (top, j) is a ramp; record j - top and pop it. Popping is safe: any later
    (smaller) j would give that same left endpoint a narrower ramp, so the top
    has already achieved its best width. Each index is pushed and popped once.

Complexity:
    Time:  O(n)
    Space: O(n) for the stack
"""
from typing import List


class Solution:
    def maxWidthRamp(self, nums: List[int]) -> int:
        stack: List[int] = []
        for i, v in enumerate(nums):
            if not stack or v < nums[stack[-1]]:
                stack.append(i)

        best = 0
        for j in range(len(nums) - 1, -1, -1):
            while stack and nums[stack[-1]] <= nums[j]:
                best = max(best, j - stack.pop())
            if not stack:
                break
        return best


class SolutionTwoPointers:
    """
    Alternative: prefix-min / suffix-max arrays + two pointers.
    prefix_min[i] = min(nums[:i+1]), suffix_max[j] = max(nums[j:]).
    If prefix_min[i] <= suffix_max[j], some ramp of width >= j - i exists, so
    widen by advancing j; otherwise advance i. O(n) time, O(n) space.
    """

    def maxWidthRamp(self, nums: List[int]) -> int:
        n = len(nums)
        prefix_min = nums[:]
        for i in range(1, n):
            prefix_min[i] = min(prefix_min[i - 1], nums[i])
        suffix_max = nums[:]
        for j in range(n - 2, -1, -1):
            suffix_max[j] = max(suffix_max[j + 1], nums[j])

        i = j = best = 0
        while j < n:
            if prefix_min[i] <= suffix_max[j]:
                best = max(best, j - i)
                j += 1
            else:
                i += 1
        return best


class SolutionSort:
    """
    Alternative: sort indices by value (stable), then sweep keeping the
    minimum index seen so far. O(n log n) time.
    """

    def maxWidthRamp(self, nums: List[int]) -> int:
        best, min_idx = 0, float("inf")
        for i in sorted(range(len(nums)), key=lambda k: nums[k]):
            best = max(best, i - min_idx)
            min_idx = min(min_idx, i)
        return int(best)


def brute(nums: List[int]) -> int:
    n = len(nums)
    return max([j - i for i in range(n) for j in range(i + 1, n) if nums[i] <= nums[j]] or [0])


if __name__ == "__main__":
    import random
    for S in (Solution, SolutionTwoPointers, SolutionSort):
        s = S()
        assert s.maxWidthRamp([6, 0, 8, 2, 1, 5]) == 4
        assert s.maxWidthRamp([9, 8, 1, 0, 1, 9, 4, 0, 4, 1]) == 7
        assert s.maxWidthRamp([5, 4, 3, 2, 1]) == 0       # strictly decreasing
        assert s.maxWidthRamp([1, 2]) == 1
        assert s.maxWidthRamp([2, 2, 2, 2]) == 3          # equal values count
        assert s.maxWidthRamp([3, 1, 2, 0]) == 1
    random.seed(1)
    for _ in range(500):
        arr = [random.randint(0, 10) for _ in range(random.randint(2, 12))]
        exp = brute(arr)
        for S in (Solution, SolutionTwoPointers, SolutionSort):
            assert S().maxWidthRamp(arr) == exp, (S.__name__, arr)
    print("All tests passed for 962. Maximum Width Ramp")

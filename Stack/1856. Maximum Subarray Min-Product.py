"""
1856. Maximum Subarray Min-Product
Difficulty: Medium
Topics: Array, Stack, Monotonic Stack, Prefix Sum

Problem:
The min-product of an array is equal to the minimum value in the array
multiplied by the array's sum.
    - For example, the array [3,2,5] (minimum value is 2) has a min-product
      of 2 * (3+2+5) = 2 * 10 = 20.

Given an array of integers nums, return the maximum min-product of any
non-empty subarray of nums. Since the answer may be large, return it modulo
10^9 + 7.

Note that the min-product should be maximized before performing the modulo
operation. Testcases are generated such that the maximum min-product without
modulo will fit in a 64-bit signed integer.

A subarray is a contiguous part of an array.

Example 1:
    Input: nums = [1,2,3,2]
    Output: 14
    Explanation: The maximum min-product is achieved with the subarray [2,3,2]
    (minimum value is 2). 2 * (2+3+2) = 2 * 7 = 14.

Example 2:
    Input: nums = [2,3,3,1,2]
    Output: 18
    Explanation: The subarray [3,3] (minimum value is 3). 3 * (3+3) = 18.

Example 3:
    Input: nums = [3,1,5,6,4,2]
    Output: 60
    Explanation: The subarray [5,6,4] (minimum value is 4). 4 * (5+6+4) = 60.

Constraints:
    1 <= nums.length <= 10^5
    1 <= nums[i] <= 10^7

Approach (Monotonic increasing stack + prefix sums):
    Fix each element nums[i] as the minimum of the subarray. Since all values
    are positive, the best subarray where nums[i] is the minimum is the widest
    one: extend left until the previous strictly-smaller element and right until
    the next smaller element. Those boundaries are exactly what a monotonic
    increasing stack gives us.

    Walk the array keeping indices of increasing values on a stack. When the
    current value is smaller than the top, the top element's right boundary is
    the current index, and its left boundary is the new stack top after popping.
    Its window sum comes from prefix sums in O(1). A sentinel 0 at the end flushes
    the stack.

    Why it works: every optimal subarray has some minimum element m; the subarray
    extended to m's maximal range only adds positive numbers, so the sum can only
    grow while the min stays m. Hence checking each element's maximal window
    covers the optimum.

Complexity:
    Time:  O(n) - each index is pushed and popped once.
    Space: O(n) - prefix sums and stack.
"""
from typing import List

MOD = 10**9 + 7


class Solution:
    def maxSumMinProduct(self, nums: List[int]) -> int:
        n = len(nums)
        prefix = [0] * (n + 1)
        for i, x in enumerate(nums):
            prefix[i + 1] = prefix[i] + x

        best = 0
        stack: List[int] = []  # indices, values strictly increasing
        for i in range(n + 1):
            cur = nums[i] if i < n else 0  # sentinel flushes the stack
            while stack and nums[stack[-1]] >= cur:
                mid = stack.pop()
                left = stack[-1] + 1 if stack else 0
                window_sum = prefix[i] - prefix[left]
                best = max(best, nums[mid] * window_sum)
            stack.append(i)
        return best % MOD


class SolutionTwoPass:
    """
    Alternative: compute previous-smaller (left) and next-smaller (right)
    boundaries in two separate monotonic-stack passes, then evaluate each
    element's window. Same O(n) complexity, arguably easier to reason about.
    """

    def maxSumMinProduct(self, nums: List[int]) -> int:
        n = len(nums)
        prefix = [0] * (n + 1)
        for i, x in enumerate(nums):
            prefix[i + 1] = prefix[i] + x

        left = [0] * n      # first index of window
        right = [n] * n     # one past last index of window
        stack: List[int] = []
        for i in range(n):
            while stack and nums[stack[-1]] >= nums[i]:
                stack.pop()
            left[i] = stack[-1] + 1 if stack else 0
            stack.append(i)
        stack.clear()
        for i in range(n - 1, -1, -1):
            while stack and nums[stack[-1]] >= nums[i]:
                stack.pop()
            right[i] = stack[-1] if stack else n
            stack.append(i)

        best = max(nums[i] * (prefix[right[i]] - prefix[left[i]]) for i in range(n))
        return best % MOD


def brute(nums: List[int]) -> int:
    best = 0
    for i in range(len(nums)):
        m, s = float("inf"), 0
        for j in range(i, len(nums)):
            m = min(m, nums[j])
            s += nums[j]
            best = max(best, m * s)
    return best % MOD


if __name__ == "__main__":
    import random

    for sol in (Solution(), SolutionTwoPass()):
        assert sol.maxSumMinProduct([1, 2, 3, 2]) == 14
        assert sol.maxSumMinProduct([2, 3, 3, 1, 2]) == 18
        assert sol.maxSumMinProduct([3, 1, 5, 6, 4, 2]) == 60
        assert sol.maxSumMinProduct([7]) == 49                  # single element
        assert sol.maxSumMinProduct([5, 5, 5, 5]) == 5 * 20     # all equal
        assert sol.maxSumMinProduct([1, 2, 3, 4, 5]) == max(
            1 * 15, 2 * 14, 3 * 12, 4 * 9, 5 * 5)               # increasing
        big = [10**7] * 10**5
        assert sol.maxSumMinProduct(big) == (10**7 * 10**12) % MOD  # modulo
        for _ in range(300):
            arr = [random.randint(1, 20) for _ in range(random.randint(1, 12))]
            assert sol.maxSumMinProduct(arr) == brute(arr), arr

    print("All tests passed!")

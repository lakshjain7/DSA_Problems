"""
1793. Maximum Score of a Good Subarray
Difficulty: Hard
Topics: Array, Two Pointers, Binary Search, Stack, Monotonic Stack

Problem
-------
You are given an array of integers nums (0-indexed) and an integer k.

The score of a subarray (i, j) is defined as
min(nums[i], nums[i+1], ..., nums[j]) * (j - i + 1). A good subarray is a
subarray where i <= k <= j.

Return the maximum possible score of a good subarray.

Example 1:
    Input: nums = [1,4,3,7,4,5], k = 3
    Output: 15
    Explanation: The optimal subarray is (1, 5) with a score of
    min(4,3,7,4,5) * (5-1+1) = 3 * 5 = 15.

Example 2:
    Input: nums = [5,5,4,5,4,1,1,1], k = 0
    Output: 20
    Explanation: The optimal subarray is (0, 4) with a score of
    min(5,5,4,5,4) * (4-0+1) = 4 * 5 = 20.

Constraints:
    1 <= nums.length <= 10^5
    1 <= nums[i] <= 2 * 10^4
    0 <= k < nums.length

Approach (greedy expansion with two pointers)
---------------------------------------------
Start with the window [k, k] and current minimum nums[k]. Repeatedly grow the
window by one element, choosing the side whose next element is LARGER
(out-of-range counts as 0). Update the running minimum and the best score
after each step.

Why greedy is safe: for any target minimum m, the best good subarray with
min >= m is the maximal window around k containing only values >= m. Always
absorbing the larger neighbour means we never cross a value smaller than
necessary while a larger one is still available on the other side — so for
every threshold m the window passes through exactly that maximal window
(the window at the moment the running min first drops below m is it).
Hence every candidate optimum is evaluated.

This is the "Largest Rectangle in Histogram" (LC 84) idea restricted to
rectangles that must contain bar k.

Complexity
----------
Time:  O(n) — each step extends the window by one.
Space: O(1).

Alternative (monotonic stack, LC 84 style)
------------------------------------------
For each index i compute left[i] / right[i] = nearest strictly-smaller
element on each side with a monotonic stack. nums[i] is the min of
(left[i], right[i]) exclusive; that rectangle is good iff
left[i] < k < right[i]. Take the max over all such i. O(n) time, O(n) space.
"""
from typing import List


def maximum_score(nums: List[int], k: int) -> int:
    n = len(nums)
    i = j = k
    cur_min = nums[k]
    best = cur_min
    while i > 0 or j < n - 1:
        left = nums[i - 1] if i > 0 else 0
        right = nums[j + 1] if j < n - 1 else 0
        if left >= right:
            i -= 1
            cur_min = min(cur_min, left)
        else:
            j += 1
            cur_min = min(cur_min, right)
        best = max(best, cur_min * (j - i + 1))
    return best


def maximum_score_stack(nums: List[int], k: int) -> int:
    n = len(nums)
    left = [-1] * n
    right = [n] * n
    stack: List[int] = []
    for idx, x in enumerate(nums):
        while stack and nums[stack[-1]] >= x:
            right[stack.pop()] = idx
        left[idx] = stack[-1] if stack else -1
        stack.append(idx)
    best = 0
    for idx in range(n):
        lo, hi = left[idx] + 1, right[idx] - 1
        if lo <= k <= hi:
            best = max(best, nums[idx] * (hi - lo + 1))
    return best


def _brute(nums: List[int], k: int) -> int:
    best = 0
    for i in range(k + 1):
        m = min(nums[i:k + 1])
        for j in range(k, len(nums)):
            m = min(m, nums[j])
            best = max(best, m * (j - i + 1))
    return best


if __name__ == "__main__":
    import random

    for f in (maximum_score, maximum_score_stack):
        assert f([1, 4, 3, 7, 4, 5], 3) == 15
        assert f([5, 5, 4, 5, 4, 1, 1, 1], 0) == 20
        assert f([7], 0) == 7                       # single element
        assert f([2, 2, 2, 2], 2) == 8              # all equal
        assert f([1, 100, 1], 1) == 100             # k at peak
        assert f([6569, 9667, 3148, 7698, 1622, 2194, 793, 9041, 1670, 1872], 5) == 9732
        assert f([1, 2, 3, 4, 5], 4) == 9           # strictly increasing, k at end

    random.seed(1793)
    for _ in range(500):
        n = random.randint(1, 12)
        arr = [random.randint(1, 20) for _ in range(n)]
        kk = random.randint(0, n - 1)
        expect = _brute(arr, kk)
        assert maximum_score(arr, kk) == expect, (arr, kk)
        assert maximum_score_stack(arr, kk) == expect, (arr, kk)
    print("All tests passed for 1793. Maximum Score of a Good Subarray")

"""
1574. Shortest Subarray to be Removed to Make Array Sorted
Difficulty: Medium
Topics: Array, Two Pointers, Binary Search, Stack, Monotonic Stack

Problem:
Given an integer array `arr`, remove a subarray (can be empty) from `arr`
such that the remaining elements in `arr` are non-decreasing.

Return the length of the shortest subarray to remove.

A subarray is a contiguous subsequence of the array.

Example 1:
    Input: arr = [1,2,3,10,4,2,3,5]
    Output: 3
    Explanation: The shortest subarray we can remove is [10,4,2] of length 3.
    The remaining elements after that will be [1,2,3,3,5] which are sorted.
    Another correct solution is to remove the subarray [3,10,4].

Example 2:
    Input: arr = [5,4,3,2,1]
    Output: 4
    Explanation: Since the array is strictly decreasing, we can only keep a
    single element. Therefore we need to remove a subarray of length 4,
    either [5,4,3,2] or [4,3,2,1].

Example 3:
    Input: arr = [1,2,3]
    Output: 0
    Explanation: The array is already non-decreasing.

Constraints:
    1 <= arr.length <= 10^5
    0 <= arr[i] <= 10^9

Approach (two pointers over sorted prefix & suffix):
    What remains after removing one contiguous block is a PREFIX + SUFFIX.
    Both must be non-decreasing on their own, and the last kept prefix value
    must be <= the first kept suffix value.

    1. Let `right` be the start of the longest non-decreasing suffix.
       If right == 0, the array is already sorted -> 0.
    2. Baseline answer: remove everything before the suffix -> `right`.
    3. Sweep `left` across the longest non-decreasing prefix. For each
       prefix end `left`, advance `right` until arr[right] >= arr[left]
       (right only ever moves forward because the prefix values are
       non-decreasing). Removing arr[left+1 .. right-1] gives length
       right - left - 1.

    Why monotone pointers are valid: as arr[left] grows, the smallest valid
    suffix start can only move right, so the total work is O(n).

Complexity:
    Time:  O(n)
    Space: O(1)

Alternative (binary search, O(n log n)):
    For each prefix end, binary-search the sorted suffix for the first value
    >= arr[left] using bisect_left.
"""

from typing import List
from bisect import bisect_left
from itertools import product


class Solution:
    def findLengthOfShortestSubarray(self, arr: List[int]) -> int:
        n = len(arr)
        right = n - 1
        while right > 0 and arr[right - 1] <= arr[right]:
            right -= 1
        if right == 0:
            return 0

        ans = right  # drop the whole prefix arr[0 .. right-1]
        left = 0
        while left < right and (left == 0 or arr[left - 1] <= arr[left]):
            while right < n and arr[right] < arr[left]:
                right += 1
            ans = min(ans, right - left - 1)
            left += 1
        return ans

    def findLengthOfShortestSubarrayBinarySearch(self, arr: List[int]) -> int:
        n = len(arr)
        r = n - 1
        while r > 0 and arr[r - 1] <= arr[r]:
            r -= 1
        if r == 0:
            return 0
        suffix = arr[r:]
        ans = r
        for i in range(r):
            if i > 0 and arr[i - 1] > arr[i]:
                break
            j = r + bisect_left(suffix, arr[i])
            ans = min(ans, j - i - 1)
        return ans


def brute(arr: List[int]) -> int:
    n = len(arr)
    best = n
    for i in range(n + 1):
        for j in range(i, n + 1):
            rest = arr[:i] + arr[j:]
            if all(rest[k] <= rest[k + 1] for k in range(len(rest) - 1)):
                best = min(best, j - i)
    return best


if __name__ == "__main__":
    s = Solution()
    tests = [
        ([1, 2, 3, 10, 4, 2, 3, 5], 3),
        ([5, 4, 3, 2, 1], 4),
        ([1, 2, 3], 0),
        ([1], 0),
        ([2, 2, 2, 1, 1, 1], 3),
        ([1, 2, 3, 10, 0, 7, 8, 9], 2),
        ([6, 3, 10, 11, 15, 20, 13, 3, 18, 12], 8),
        ([13, 0, 14, 7, 18, 18, 18, 16, 8, 15, 20], 8),
    ]
    for arr, exp in tests:
        assert s.findLengthOfShortestSubarray(arr) == exp, (arr, exp)
        assert s.findLengthOfShortestSubarrayBinarySearch(arr) == exp, (arr, exp)

    # exhaustive cross-check on small arrays
    for n in range(1, 7):
        for arr in product(range(4), repeat=n):
            a = list(arr)
            b = brute(a)
            assert s.findLengthOfShortestSubarray(a) == b, a
            assert s.findLengthOfShortestSubarrayBinarySearch(a) == b, a
    print("All tests passed!")

"""
80. Remove Duplicates from Sorted Array II
Difficulty: Medium
Topics: Array, Two Pointers

Problem:
Given an integer array nums sorted in non-decreasing order, remove some duplicates
in-place such that each unique element appears at most twice. The relative order of
the elements should be kept the same.

Since it is impossible to change the length of the array in some languages, you must
instead have the result be placed in the first part of the array nums. More formally,
if there are k elements after removing the duplicates, then the first k elements of
nums should hold the final result. It does not matter what you leave beyond the first
k elements.

Return k after placing the final result in the first k slots of nums.

Do not allocate extra space for another array. You must do this by modifying the input
array in-place with O(1) extra memory.

Example 1:
    Input: nums = [1,1,1,2,2,3]
    Output: 5, nums = [1,1,2,2,3,_]

Example 2:
    Input: nums = [0,0,1,1,1,1,2,3,3]
    Output: 7, nums = [0,0,1,1,2,3,3,_,_]

Constraints:
    1 <= nums.length <= 3 * 10^4
    -10^4 <= nums[i] <= 10^4
    nums is sorted in non-decreasing order.

Approach (slow/fast two pointers, "compare with k-2"):
    `write` marks the length of the valid prefix built so far. Scan every number x.
    Because the array is sorted, x may be appended iff the prefix has fewer than two
    elements OR x != nums[write - 2]. If nums[write-2] == x, then (sortedness) both
    nums[write-2] and nums[write-1] equal x, so x would be a third copy.
    The read pointer is always >= write, so overwriting never destroys unread data.

    This generalises to "at most m copies": compare with nums[write - m].

Complexity:
    Time:  O(n) — single pass.
    Space: O(1) — in place.
"""

from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        write = 0
        for x in nums:
            if write < 2 or nums[write - 2] != x:
                nums[write] = x
                write += 1
        return write

    # Alternative: explicit run-length counting. Same O(n)/O(1), more verbose but
    # makes the "count copies of current value" idea explicit.
    def removeDuplicatesCount(self, nums: List[int]) -> int:
        write, count = 0, 0
        for i, x in enumerate(nums):
            count = count + 1 if i > 0 and x == nums[i - 1] else 1
            if count <= 2:
                nums[write] = x
                write += 1
        return write

    # Generalised version: allow at most m copies of each value.
    def removeDuplicatesAtMost(self, nums: List[int], m: int) -> int:
        write = 0
        for x in nums:
            if write < m or nums[write - m] != x:
                nums[write] = x
                write += 1
        return write


def _brute(nums: List[int], m: int = 2) -> List[int]:
    out, seen = [], {}
    for x in nums:
        seen[x] = seen.get(x, 0) + 1
        if seen[x] <= m:
            out.append(x)
    return out


if __name__ == "__main__":
    import random

    s = Solution()
    cases = [
        ([1, 1, 1, 2, 2, 3], [1, 1, 2, 2, 3]),
        ([0, 0, 1, 1, 1, 1, 2, 3, 3], [0, 0, 1, 1, 2, 3, 3]),
        ([1], [1]),
        ([1, 1], [1, 1]),
        ([1, 1, 1], [1, 1]),
        ([1, 2, 3], [1, 2, 3]),
        ([5, 5, 5, 5, 5, 5], [5, 5]),
        ([-3, -3, -3, 0, 0, 0, 7], [-3, -3, 0, 0, 7]),
    ]
    for fn in (s.removeDuplicates, s.removeDuplicatesCount):
        for arr, expected in cases:
            a = arr[:]
            k = fn(a)
            assert k == len(expected) and a[:k] == expected, (fn.__name__, arr, a[:k])

    # Randomised check incl. generalised m
    for _ in range(500):
        arr = sorted(random.randint(-5, 5) for _ in range(random.randint(1, 30)))
        for fn in (s.removeDuplicates, s.removeDuplicatesCount):
            a = arr[:]
            k = fn(a)
            assert a[:k] == _brute(arr)
        m = random.randint(1, 4)
        a = arr[:]
        k = s.removeDuplicatesAtMost(a, m)
        assert a[:k] == _brute(arr, m)

    print("All tests passed for 80. Remove Duplicates from Sorted Array II")

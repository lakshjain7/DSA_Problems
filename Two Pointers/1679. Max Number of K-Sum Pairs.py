"""
1679. Max Number of K-Sum Pairs
Difficulty: Medium
Topics: Array, Hash Table, Two Pointers, Sorting

Problem:
You are given an integer array `nums` and an integer `k`.

In one operation, you can pick two numbers from the array whose sum equals k
and remove them from the array.

Return the maximum number of operations you can perform on the array.

Example 1:
  Input: nums = [1,2,3,4], k = 5
  Output: 2
  Explanation: Remove 1 and 4 -> [2,3]; remove 2 and 3 -> []. 2 operations.

Example 2:
  Input: nums = [3,1,3,4,3], k = 6
  Output: 1
  Explanation: Remove the first two 3's -> [1,4,3]. No more pairs sum to 6.

Constraints:
  1 <= nums.length <= 10^5
  1 <= nums[i] <= 10^9
  1 <= k <= 10^9

Approach (Sort + Two Pointers):
  Sort nums, place `lo` at the start and `hi` at the end.
    - nums[lo] + nums[hi] == k: pair them, count += 1, move both inward.
    - sum < k: nums[lo] is too small to pair with anything still available
      (nums[hi] is the largest remaining), so discard it: lo += 1.
    - sum > k: nums[hi] is too large to pair with anything (nums[lo] is the
      smallest remaining), so discard it: hi -= 1.
  Each discard is safe because the discarded element provably has no partner,
  and pairing whenever possible is optimal by an exchange argument: if an
  optimal solution pairs nums[lo] or nums[hi] differently, the partners can be
  swapped without reducing the count.

Complexity:
  Time:  O(n log n) for sorting, O(n) for the scan
  Space: O(1) extra (ignoring the sort's internal space)

Alternative (Hash map, one pass):
  Keep counts of unmatched numbers. For each x, if k - x has a positive count,
  consume it and count a pair; otherwise record x. O(n) time, O(n) space.
"""
from collections import defaultdict
from typing import List


def maxOperations(nums: List[int], k: int) -> int:
    nums = sorted(nums)
    lo, hi = 0, len(nums) - 1
    ops = 0
    while lo < hi:
        s = nums[lo] + nums[hi]
        if s == k:
            ops += 1
            lo += 1
            hi -= 1
        elif s < k:
            lo += 1
        else:
            hi -= 1
    return ops


def maxOperations_hashmap(nums: List[int], k: int) -> int:
    pending = defaultdict(int)
    ops = 0
    for x in nums:
        if pending[k - x] > 0:
            pending[k - x] -= 1
            ops += 1
        else:
            pending[x] += 1
    return ops


if __name__ == "__main__":
    import random

    for fn in (maxOperations, maxOperations_hashmap):
        assert fn([1, 2, 3, 4], 5) == 2
        assert fn([3, 1, 3, 4, 3], 6) == 1
        assert fn([1], 2) == 0                  # single element
        assert fn([1, 1], 2) == 1               # pair of equal halves
        assert fn([2, 2, 2, 2, 2], 4) == 2      # odd count of halves
        assert fn([5, 5, 5], 3) == 0            # nothing fits
        assert fn([5 * 10**8, 5 * 10**8, 10**9], 10**9) == 1  # large values
        assert fn([1, 5, 1, 5, 1, 5], 6) == 3
        assert fn([4, 4, 1, 3, 1, 3, 2, 2, 5, 5, 1, 5, 2, 1, 2, 3, 5, 4], 2) == 2

    random.seed(1679)
    for _ in range(300):
        arr = [random.randint(1, 10) for _ in range(random.randint(1, 20))]
        k = random.randint(2, 20)
        assert maxOperations(arr, k) == maxOperations_hashmap(arr, k)
    print("All tests passed for 1679. Max Number of K-Sum Pairs")

"""
1675. Minimize Deviation in Array
Difficulty: Hard
Topics: Array, Greedy, Heap (Priority Queue), Ordered Set

Problem:
You are given an array nums of n positive integers.

You can perform two types of operations on any element of the array any
number of times:
    - If the element is even, divide it by 2.
      e.g. [1,2,3,4] -> divide the last element -> [1,2,3,2]
    - If the element is odd, multiply it by 2.
      e.g. [1,2,3,4] -> multiply the first element -> [2,2,3,4]

The deviation of the array is the maximum difference between any two
elements in the array.

Return the minimum deviation the array can have after performing some number
of operations.

Example 1:
    Input: nums = [1,2,3,4]
    Output: 1
    Explanation: Transform to [1,2,3,2], then to [2,2,3,2]; deviation 3-2 = 1.

Example 2:
    Input: nums = [4,1,5,20,3]
    Output: 3
    Explanation: Transform to [4,2,5,5,3]; deviation 5-2 = 3.

Example 3:
    Input: nums = [2,10,8]
    Output: 3

Constraints:
    - n == nums.length
    - 2 <= n <= 5 * 10^4
    - 1 <= nums[i] <= 10^9

Approach (max-heap, shrink from the top):
    Each number can only move within a fixed chain of values:
        odd x  -> {x, 2x}               (2x is its maximum)
        even x -> {x, x/2, x/4, ..., odd part}   (x is its maximum)
    So first push every number to its MAXIMUM (double the odds). Now every
    element can only decrease. Deviation = max - min. The only move that
    can possibly help is decreasing the current maximum (decreasing anything
    else can only lower min or leave max unchanged). So repeatedly:
        - pop the max, record deviation (max - current_min)
        - if the max is even, halve it, update min, push it back
        - if the max is odd, it can't decrease any further -> stop
    Python's heapq is a min-heap, so store negatives.

    Why it is optimal: every reachable configuration is obtained by
    choosing how far to halve each element; the greedy explores, in order,
    every distinct possible maximum, each time with the largest possible
    minimum for it.

Complexity:
    Let M = max(nums). Each element is halved at most log2(M) times.
    Time:  O(n log M log n)
    Space: O(n) for the heap.

Alternative (sorted set / two-ended):
    Same greedy with a sorted container (e.g. SortedList) that gives both
    min and max in O(log n). Implemented below using a plain sorted list
    with bisect to stay dependency-free (O(n) inserts, fine for tests) as
    `minimum_deviation_sorted`.
"""

import bisect
import heapq
from typing import List


def minimum_deviation(nums: List[int]) -> int:
    heap = []
    lo = float("inf")
    for x in nums:
        if x % 2:
            x *= 2
        heap.append(-x)
        lo = min(lo, x)
    heapq.heapify(heap)

    best = -heap[0] - lo
    while True:
        hi = -heapq.heappop(heap)
        best = min(best, hi - lo)
        if hi % 2:          # odd max: can't shrink further
            break
        hi //= 2
        lo = min(lo, hi)
        heapq.heappush(heap, -hi)
    return best


def minimum_deviation_sorted(nums: List[int]) -> int:
    arr = sorted(x * 2 if x % 2 else x for x in nums)
    best = arr[-1] - arr[0]
    while arr[-1] % 2 == 0:
        hi = arr.pop()
        bisect.insort(arr, hi // 2)
        best = min(best, arr[-1] - arr[0])
    return best


def _brute(nums: List[int]) -> int:
    """Try every combination of reachable values (tiny inputs only)."""
    from itertools import product
    options = []
    for x in nums:
        top = x * 2 if x % 2 else x
        vals = []
        while True:
            vals.append(top)
            if top % 2:
                break
            top //= 2
        options.append(vals)
    return min(max(c) - min(c) for c in product(*options))


if __name__ == "__main__":
    for fn in (minimum_deviation, minimum_deviation_sorted):
        assert fn([1, 2, 3, 4]) == 1
        assert fn([4, 1, 5, 20, 3]) == 3
        assert fn([2, 10, 8]) == 3
        assert fn([3, 5]) == 1                 # 6 & 5 (or 3 & 5 -> 2)
        assert fn([1, 1]) == 0                 # identical elements
        assert fn([8, 1]) == 0                 # 2 and 2
        assert fn([7, 7, 7]) == 0

    import random
    random.seed(1675)
    for _ in range(400):
        arr = [random.randint(1, 64) for _ in range(random.randint(2, 5))]
        expected = _brute(arr)
        assert minimum_deviation(arr) == expected, arr
        assert minimum_deviation_sorted(arr) == expected, arr

    print("All tests passed!")

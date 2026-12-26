"""
373. Find K Pairs with Smallest Sums
Difficulty: Medium
Topics: Array, Heap (Priority Queue), Binary Search

Problem
-------
You are given two integer arrays nums1 and nums2, both sorted in
non-decreasing order, and an integer k. A pair (u, v) takes one element u
from nums1 and one element v from nums2. Return the k pairs with the
smallest sums.

Example 1:
    Input:  nums1 = [1, 7, 11], nums2 = [2, 4, 6], k = 3
    Output: [[1, 2], [1, 4], [1, 6]]

Example 2:
    Input:  nums1 = [1, 1, 2], nums2 = [1, 2, 3], k = 2
    Output: [[1, 1], [1, 1]]

Constraints:
    1 <= nums1.length, nums2.length <= 10^5
    -10^9 <= nums1[i], nums2[i] <= 10^9
    nums1 and nums2 are sorted in non-decreasing order
    1 <= k <= 10^4
    k <= nums1.length * nums2.length

Approach (k-way merge with a min-heap)
--------------------------------------
Fix an index i in nums1. The pairs (nums1[i], nums2[0]), (nums1[i], nums2[1]),
... form a list already sorted by sum. The task is therefore to take the first
k items from the merge of len(nums1) sorted lists.

* Seed the heap with the head (i, 0) of each list. Only the first k rows can
  matter, since row i is preceded by i rows whose heads are no larger.
* Pop the smallest sum (i, j), record it, and push its successor (i, j + 1).

The heap always holds the smallest unused pair of every row, so each pop is
the global minimum of what remains. Each pair has exactly one predecessor, so
no visited set is needed.

Complexity (m = len(nums1))
---------------------------
Time:  O(k log(min(m, k)))
Space: O(min(m, k)) besides the output

Alternative (binary search on the sum)
--------------------------------------
Find the smallest sum s such that at least k pairs have sum <= s, counting
pairs with a two-pointer sweep in O(m + n). Take every pair with sum < s
(fewer than k of them), then fill up with pairs of sum exactly s.
Time O((m + n) log(range) + k), O(1) extra space; pairs come out unordered.
"""

import heapq
from bisect import bisect_left
from typing import List


def k_smallest_pairs(nums1: List[int], nums2: List[int], k: int) -> List[List[int]]:
    # Heads are in non-decreasing order, so this list is already a valid heap.
    heap = [(nums1[i] + nums2[0], i, 0) for i in range(min(k, len(nums1)))]
    result: List[List[int]] = []

    while heap and len(result) < k:
        _, i, j = heapq.heappop(heap)
        result.append([nums1[i], nums2[j]])
        if j + 1 < len(nums2):
            heapq.heappush(heap, (nums1[i] + nums2[j + 1], i, j + 1))

    return result


def k_smallest_pairs_binary_search(
    nums1: List[int], nums2: List[int], k: int
) -> List[List[int]]:
    """Alternative: binary search for the k-th smallest sum."""

    def count_at_most(limit: int) -> int:
        total, j = 0, len(nums2)
        for u in nums1:
            while j > 0 and u + nums2[j - 1] > limit:
                j -= 1
            if j == 0:
                break
            total += j
        return total

    low, high = nums1[0] + nums2[0], nums1[-1] + nums2[-1]
    while low < high:
        mid = (low + high) // 2
        if count_at_most(mid) >= k:
            high = mid
        else:
            low = mid + 1
    kth_sum = low

    result: List[List[int]] = []
    for u in nums1:  # all pairs strictly below the k-th sum
        if u + nums2[0] >= kth_sum:
            break
        for v in nums2:
            if u + v >= kth_sum:
                break
            result.append([u, v])

    for u in nums1:  # fill the remainder with ties
        j = bisect_left(nums2, kth_sum - u)
        while len(result) < k and j < len(nums2) and u + nums2[j] == kth_sum:
            result.append([u, nums2[j]])
            j += 1
        if len(result) == k:
            break

    return result


if __name__ == "__main__":
    import random

    assert k_smallest_pairs([1, 7, 11], [2, 4, 6], 3) == [[1, 2], [1, 4], [1, 6]]
    assert k_smallest_pairs([1, 1, 2], [1, 2, 3], 2) == [[1, 1], [1, 1]]
    assert k_smallest_pairs([1], [1], 1) == [[1, 1]]
    assert k_smallest_pairs([1, 2], [3], 2) == [[1, 3], [2, 3]]       # k = all pairs
    assert k_smallest_pairs([-5, 0], [-3, 4], 2) == [[-5, -3], [0, -3]]  # negatives

    # Ties allow several valid answers, so compare the sums with brute force
    # and check that no pair is used more often than it is available.
    from collections import Counter

    rng = random.Random(373)
    for _ in range(1000):
        a = sorted(rng.randint(-6, 6) for _ in range(rng.randint(1, 6)))
        b = sorted(rng.randint(-6, 6) for _ in range(rng.randint(1, 6)))
        k = rng.randint(1, len(a) * len(b))
        available = Counter((u, v) for u in a for v in b)
        expected = sorted(u + v for u in a for v in b)[:k]
        for solve in (k_smallest_pairs, k_smallest_pairs_binary_search):
            pairs = solve(a, b, k)
            assert sorted(u + v for u, v in pairs) == expected, (a, b, k)
            assert not Counter(map(tuple, pairs)) - available, (a, b, k)

    # Large input
    big = list(range(10**5))
    assert len(k_smallest_pairs(big, big, 10**4)) == 10**4
    assert len(k_smallest_pairs_binary_search(big, big, 10**4)) == 10**4

    print("All tests passed!")

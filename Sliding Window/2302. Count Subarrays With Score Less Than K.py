"""
2302. Count Subarrays With Score Less Than K
Difficulty: Hard
Topics: Array, Binary Search, Sliding Window, Prefix Sum

Problem:
The score of an array is defined as the product of its sum and its length.
    For example, the score of [1, 2, 3, 4, 5] is (1 + 2 + 3 + 4 + 5) * 5 = 75.

Given a positive integer array nums and an integer k, return the number of
non-empty subarrays of nums whose score is strictly less than k.

A subarray is a contiguous sequence of elements within an array.

Example 1:
    Input: nums = [2,1,4,3,5], k = 10
    Output: 6
    Explanation: The 6 subarrays having scores less than 10 are:
    [2] (score 2), [1] (score 1), [4] (score 4), [3] (score 3), [5] (score 5),
    [2,1] (score (2+1)*2 = 6).
    [1,4] has score 10 and [2,1,4] has score 21, which are not < 10.

Example 2:
    Input: nums = [1,1,1], k = 5
    Output: 5
    Explanation: Every subarray except [1,1,1] has a score less than 5.
    [1,1,1] has a score (1+1+1)*3 = 9, which is greater than 5.

Constraints:
    1 <= nums.length <= 10^5
    1 <= nums[i] <= 10^5
    1 <= k <= 10^15

Approach (variable sliding window):
    Because every nums[i] is positive, score(l, r) = sum(l..r) * (r-l+1) is
    monotone: extending a window can only increase it, shrinking it can only
    decrease it. So for each right end r, the set of valid left ends is a
    contiguous range [l, r], and l never moves backwards as r grows.

    Expand r, add nums[r] to the running sum, then while
    window_sum * window_len >= k, drop nums[l] and advance l. Every subarray
    ending at r and starting in [l, r] is valid -> add (r - l + 1).

Complexity:
    Time:  O(n)  — each index enters and leaves the window once
    Space: O(1)

Alternative (prefix sums + binary search):
    For each r, binary-search the smallest l with
    (prefix[r+1] - prefix[l]) * (r - l + 1) < k, using monotonicity in l.
    O(n log n) time, O(n) space.
"""
from typing import List


def count_subarrays(nums: List[int], k: int) -> int:
    count = 0
    window_sum = 0
    left = 0
    for right, value in enumerate(nums):
        window_sum += value
        while left <= right and window_sum * (right - left + 1) >= k:
            window_sum -= nums[left]
            left += 1
        count += right - left + 1
    return count


def count_subarrays_binary_search(nums: List[int], k: int) -> int:
    n = len(nums)
    prefix = [0] * (n + 1)
    for i, v in enumerate(nums):
        prefix[i + 1] = prefix[i] + v

    count = 0
    for r in range(n):
        lo, hi = 0, r + 1  # find smallest l in [0, r+1] with valid score
        while lo < hi:
            mid = (lo + hi) // 2
            if (prefix[r + 1] - prefix[mid]) * (r - mid + 1) < k:
                hi = mid
            else:
                lo = mid + 1
        count += r + 1 - lo
    return count


def _brute(nums: List[int], k: int) -> int:
    n, c = len(nums), 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += nums[j]
            if s * (j - i + 1) < k:
                c += 1
    return c


if __name__ == "__main__":
    for f in (count_subarrays, count_subarrays_binary_search):
        assert f([2, 1, 4, 3, 5], 10) == 6
        assert f([1, 1, 1], 5) == 5
        assert f([5], 5) == 0               # single element equal to k
        assert f([5], 6) == 1
        assert f([10, 10, 10], 1) == 0      # nothing fits
        assert f([1, 1, 1, 1], 10**15) == 10  # everything fits: n(n+1)/2
    import random
    for _ in range(300):
        arr = [random.randint(1, 20) for _ in range(random.randint(1, 25))]
        kk = random.randint(1, 500)
        expected = _brute(arr, kk)
        assert count_subarrays(arr, kk) == expected
        assert count_subarrays_binary_search(arr, kk) == expected
    print("All tests passed for 2302. Count Subarrays With Score Less Than K")

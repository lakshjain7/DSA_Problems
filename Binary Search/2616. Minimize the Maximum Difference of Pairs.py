"""
2616. Minimize the Maximum Difference of Pairs
Difficulty: Medium
Topics: Array, Binary Search, Greedy, Sorting

Problem:
You are given a 0-indexed integer array nums and an integer p. Find p pairs of
indices of nums such that the maximum difference amongst all the pairs is
minimized. Also, ensure no index appears more than once amongst the p pairs.

Note that for a pair of elements at the index i and j, the difference of this
pair is |nums[i] - nums[j]|, where |x| represents the absolute value of x.

Return the minimum maximum difference among all p pairs. We define the maximum
of an empty set to be zero.

Example 1:
    Input: nums = [10,1,2,7,1,3], p = 2
    Output: 1
    Explanation: The first pair is formed from indices 1 and 4, and the second
    pair is formed from indices 2 and 5. The maximum difference is
    max(|nums[1] - nums[4]|, |nums[2] - nums[5]|) = max(0, 1) = 1.

Example 2:
    Input: nums = [4,2,1,2], p = 1
    Output: 0
    Explanation: Let the indices 1 and 3 form a pair. The difference of that
    pair is |2 - 2| = 0, which is the minimum we can attain.

Constraints:
    1 <= nums.length <= 10^5
    0 <= nums[i] <= 10^9
    0 <= p <= (nums.length) / 2

Approach (Binary Search on the Answer + Greedy check):
    "Minimize the maximum" is the classic signal for binary searching the
    answer. Define feasible(D) = "can we form at least p disjoint pairs, each
    with difference <= D?". feasible is monotonic: if D works, any larger D
    also works. So binary search the smallest feasible D in [0, max - min].

    Checking feasible(D): sort nums. In a sorted array an optimal pairing only
    ever pairs adjacent elements (swapping argument: crossing pairs can be
    uncrossed without increasing any difference). Scan left to right; if
    nums[i+1] - nums[i] <= D, take the pair and jump to i+2, else move to i+1.
    Greedily taking the earliest valid pair is optimal: if an optimal solution
    skips pair (i, i+1), replacing its pair that uses i+1 with (i, i+1) never
    reduces the count.

Complexity:
    Time:  O(n log n + n log(max(nums)))  sort + ~30 greedy passes
    Space: O(1) extra (O(n) if sort copy counted)
"""
from typing import List


class Solution:
    def minimizeMax(self, nums: List[int], p: int) -> int:
        if p == 0:
            return 0
        nums = sorted(nums)
        n = len(nums)

        def can_form(limit: int) -> bool:
            count = i = 0
            while i < n - 1:
                if nums[i + 1] - nums[i] <= limit:
                    count += 1
                    if count >= p:
                        return True
                    i += 2
                else:
                    i += 1
            return False

        lo, hi = 0, nums[-1] - nums[0]
        while lo < hi:
            mid = (lo + hi) // 2
            if can_form(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo


class SolutionCandidateSearch:
    """
    Alternative: binary search over the sorted set of adjacent differences
    instead of the full numeric range. The answer is always one of the adjacent
    gaps (or 0), so searching over those candidates needs only O(log n) checks.
    Same overall O(n log n) time.
    """

    def minimizeMax(self, nums: List[int], p: int) -> int:
        if p == 0:
            return 0
        nums = sorted(nums)
        n = len(nums)
        gaps = sorted({nums[i + 1] - nums[i] for i in range(n - 1)})

        def can_form(limit: int) -> bool:
            count = i = 0
            while i < n - 1:
                if nums[i + 1] - nums[i] <= limit:
                    count += 1
                    i += 2
                else:
                    i += 1
            return count >= p

        lo, hi = 0, len(gaps) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if can_form(gaps[mid]):
                hi = mid
            else:
                lo = mid + 1
        return gaps[lo]


def brute(nums: List[int], p: int) -> int:
    n = len(nums)
    best = float("inf")

    def rec(used: int, k: int, cur: int) -> None:
        nonlocal best
        if k == p:
            best = min(best, cur)
            return
        for i in range(n):
            if used >> i & 1:
                continue
            for j in range(i + 1, n):
                if used >> j & 1:
                    continue
                rec(used | 1 << i | 1 << j, k + 1, max(cur, abs(nums[i] - nums[j])))
    rec(0, 0, 0)
    return 0 if p == 0 else best


if __name__ == "__main__":
    import random
    for S in (Solution, SolutionCandidateSearch):
        s = S()
        assert s.minimizeMax([10, 1, 2, 7, 1, 3], 2) == 1
        assert s.minimizeMax([4, 2, 1, 2], 1) == 0
        assert s.minimizeMax([5], 0) == 0
        assert s.minimizeMax([1, 100], 1) == 99
        assert s.minimizeMax([3, 3, 3, 3], 2) == 0
        assert s.minimizeMax([1, 2, 3, 4], 2) == 1
        assert s.minimizeMax([0, 5, 10, 15, 20, 25], 3) == 5
    random.seed(7)
    for _ in range(300):
        n = random.randint(1, 8)
        arr = [random.randint(0, 20) for _ in range(n)]
        p = random.randint(0, n // 2)
        exp = brute(arr, p)
        assert Solution().minimizeMax(arr, p) == exp, (arr, p)
        assert SolutionCandidateSearch().minimizeMax(arr, p) == exp, (arr, p)
    print("All tests passed for 2616. Minimize the Maximum Difference of Pairs")

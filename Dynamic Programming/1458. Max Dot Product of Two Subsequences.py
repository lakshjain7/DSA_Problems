"""
1458. Max Dot Product of Two Subsequences
Difficulty: Hard
Topics: Array, Dynamic Programming

Problem:
Given two arrays nums1 and nums2.
Return the maximum dot product between non-empty subsequences of nums1 and
nums2 with the same length.
A subsequence of an array is a new array which is formed from the original
array by deleting some (can be none) of the elements without disturbing the
relative positions of the remaining elements. (i.e., [2,3,5] is a subsequence
of [1,2,3,4,5] while [1,5,3] is not).

Example 1:
    Input: nums1 = [2,1,-2,5], nums2 = [3,0,-6]
    Output: 18
    Explanation: Take subsequence [2,-2] from nums1 and subsequence [3,-6]
    from nums2. Their dot product is (2*3 + (-2)*(-6)) = 18.

Example 2:
    Input: nums1 = [3,-2], nums2 = [2,-6,7]
    Output: 21
    Explanation: Take subsequence [3] from nums1 and subsequence [7] from
    nums2. Their dot product is (3*7) = 21.

Example 3:
    Input: nums1 = [-1,-1], nums2 = [1,1]
    Output: -1
    Explanation: Take subsequence [-1] from nums1 and subsequence [1] from
    nums2. Their dot product is -1.

Constraints:
    1 <= nums1.length, nums2.length <= 500
    -1000 <= nums1[i], nums2[i] <= 1000

Approach (LCS-style DP with a "non-empty" twist):
    dp[i][j] = best dot product using a NON-EMPTY pair of equal-length
    subsequences from nums1[:i] and nums2[:j].
    For the last elements a = nums1[i-1], b = nums2[j-1] we can:
      1. pair them and start fresh:        a*b
      2. pair them and extend a prior pick: dp[i-1][j-1] + a*b
      3. skip a:                            dp[i-1][j]
      4. skip b:                            dp[i][j-1]
    dp[i][j] = max of these. Base cells (i == 0 or j == 0) are -inf because
    an empty prefix cannot form a non-empty subsequence.
    Option 1 is what makes the "non-empty" constraint work: when every
    product is negative the answer is the single least-negative product,
    not 0 (which a plain LCS-with-zero-base would wrongly return).
    Equivalently option 2 can be written as max(dp[i-1][j-1], 0) + a*b.

Complexity:
    Time:  O(m * n)
    Space: O(n) using a rolling 1-D row (O(m * n) for the 2-D table).

Alternative (top-down memoization):
    f(i, j) = max(nums1[i]*nums2[j] + max(f(i+1, j+1), 0), f(i+1, j),
    f(i, j+1)) with f = -inf past either end. Same complexity, O(m*n) space.
"""
from functools import lru_cache
from itertools import combinations
from typing import List

NEG_INF = float("-inf")


def max_dot_product(nums1: List[int], nums2: List[int]) -> int:
    n = len(nums2)
    prev = [NEG_INF] * (n + 1)
    for a in nums1:
        cur = [NEG_INF] * (n + 1)
        for j in range(1, n + 1):
            prod = a * nums2[j - 1]
            cur[j] = max(
                prod + max(prev[j - 1], 0),  # pair a with b (fresh or extend)
                prev[j],                     # skip a
                cur[j - 1],                  # skip b
            )
        prev = cur
    return int(prev[n])


def max_dot_product_memo(nums1: List[int], nums2: List[int]) -> int:
    m, n = len(nums1), len(nums2)

    @lru_cache(maxsize=None)
    def f(i: int, j: int) -> float:
        if i == m or j == n:
            return NEG_INF
        prod = nums1[i] * nums2[j]
        return max(prod + max(f(i + 1, j + 1), 0), f(i + 1, j), f(i, j + 1))

    return int(f(0, 0))


def _brute(nums1: List[int], nums2: List[int]) -> int:
    best = NEG_INF
    for k in range(1, min(len(nums1), len(nums2)) + 1):
        for s1 in combinations(nums1, k):
            for s2 in combinations(nums2, k):
                best = max(best, sum(x * y for x, y in zip(s1, s2)))
    return int(best)


if __name__ == "__main__":
    import random
    import sys

    sys.setrecursionlimit(10000)

    cases = [
        ([2, 1, -2, 5], [3, 0, -6], 18),
        ([3, -2], [2, -6, 7], 21),
        ([-1, -1], [1, 1], -1),
        ([5], [-3], -15),
        ([0], [0], 0),
        ([-5, -3], [-2, -4], 22),  # (-5)(-2) + (-3)(-4)
    ]

    for f in (max_dot_product, max_dot_product_memo):
        for a, b, exp in cases:
            assert f(a, b) == exp, (f.__name__, a, b, f(a, b), exp)

    random.seed(1458)
    for _ in range(300):
        a = [random.randint(-6, 6) for _ in range(random.randint(1, 6))]
        b = [random.randint(-6, 6) for _ in range(random.randint(1, 6))]
        exp = _brute(a, b)
        assert max_dot_product(a, b) == exp, (a, b)
        assert max_dot_product_memo(a, b) == exp, (a, b)

    # Max-size stress: all-negative vs all-positive -> least-negative product
    a = [-1000] * 499 + [-1]
    b = [1] + [1000] * 499
    assert max_dot_product(a, b) == -1

    print("All tests passed for 1458. Max Dot Product of Two Subsequences")

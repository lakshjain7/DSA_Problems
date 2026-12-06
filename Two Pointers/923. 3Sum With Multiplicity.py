"""
923. 3Sum With Multiplicity
Difficulty: Medium
Topics: Array, Hash Table, Two Pointers, Sorting, Counting

Problem:
Given an integer array arr, and an integer target, return the number of tuples
i, j, k such that i < j < k and arr[i] + arr[j] + arr[k] == target.
As the answer can be very large, return it modulo 10^9 + 7.

Example 1:
    Input: arr = [1,1,2,2,3,3,4,4,5,5], target = 8
    Output: 20
    Explanation:
    Enumerating by the values (arr[i], arr[j], arr[k]):
    (1, 2, 5) occurs 8 times; (1, 3, 4) occurs 8 times;
    (2, 2, 4) occurs 2 times; (2, 3, 3) occurs 2 times.

Example 2:
    Input: arr = [1,1,2,2,2,2], target = 5
    Output: 12
    Explanation: arr[i] = 1, arr[j] = arr[k] = 2 occurs 12 times:
    choose one 1 from [1,1] in 2 ways, and two 2s from [2,2,2,2] in 6 ways.

Example 3:
    Input: arr = [2,1,3], target = 6
    Output: 1

Constraints:
    3 <= arr.length <= 3000
    0 <= arr[i] <= 100
    0 <= target <= 300

Approach (sort + two pointers with run-length counting):
    Sort the array. Fix index i as the smallest element of the triple, then
    run two pointers lo = i+1, hi = n-1 on the suffix looking for pairs that
    sum to target - arr[i].
    When arr[lo] + arr[hi] hits the needed sum there are two cases:
      * arr[lo] != arr[hi]: count the run of equal values on the left (L) and
        the run on the right (R). Every left copy pairs with every right copy:
        L * R pairs. Skip both runs.
      * arr[lo] == arr[hi]: every element between lo and hi is that same
        value (array is sorted), so the number of pairs is C(m, 2) with
        m = hi - lo + 1. Stop scanning for this i.
    Because i is a fixed index (not value), duplicates at position i are
    naturally counted once each, which gives exact index-tuple counts.

Complexity:
    Time:  O(n^2)  — n outer iterations, each a linear two-pointer scan.
    Space: O(1) extra (ignoring sort's internal space).

Alternative (count values, combinatorics):
    Values are in [0, 100]. Count each value, then enumerate value triples
    x <= y <= z with x + y + z == target and add the combinatorial count:
        x<y<z:  c[x]*c[y]*c[z]
        x==y<z: C(c[x],2)*c[z]
        x<y==z: c[x]*C(c[y],2)
        x==y==z: C(c[x],3)
    Time O(n + V^2) with V = 101, Space O(V).
"""
from typing import List
from collections import Counter

MOD = 10**9 + 7


def three_sum_multi(arr: List[int], target: int) -> int:
    arr = sorted(arr)
    n = len(arr)
    total = 0
    for i in range(n - 2):
        need = target - arr[i]
        lo, hi = i + 1, n - 1
        while lo < hi:
            s = arr[lo] + arr[hi]
            if s < need:
                lo += 1
            elif s > need:
                hi -= 1
            elif arr[lo] != arr[hi]:
                left = right = 1
                while lo + 1 < hi and arr[lo + 1] == arr[lo]:
                    left += 1
                    lo += 1
                while hi - 1 > lo and arr[hi - 1] == arr[hi]:
                    right += 1
                    hi -= 1
                total += left * right
                lo += 1
                hi -= 1
            else:
                m = hi - lo + 1
                total += m * (m - 1) // 2
                break
    return total % MOD


def three_sum_multi_counting(arr: List[int], target: int) -> int:
    c = Counter(arr)
    total = 0
    for x in range(101):
        for y in range(x, 101):
            z = target - x - y
            if z < y or z > 100:
                continue
            if x == y == z:
                total += c[x] * (c[x] - 1) * (c[x] - 2) // 6
            elif x == y:
                total += c[x] * (c[x] - 1) // 2 * c[z]
            elif y == z:
                total += c[x] * c[y] * (c[y] - 1) // 2
            else:
                total += c[x] * c[y] * c[z]
    return total % MOD


def _brute(arr: List[int], target: int) -> int:
    n = len(arr)
    return sum(
        1
        for i in range(n)
        for j in range(i + 1, n)
        for k in range(j + 1, n)
        if arr[i] + arr[j] + arr[k] == target
    ) % MOD


if __name__ == "__main__":
    import random

    cases = [
        ([1, 1, 2, 2, 3, 3, 4, 4, 5, 5], 8, 20),
        ([1, 1, 2, 2, 2, 2], 5, 12),
        ([2, 1, 3], 6, 1),
        ([0, 0, 0], 0, 1),
        ([0, 0, 0, 0], 0, 4),
        ([1, 2, 3], 100, 0),
        ([100, 100, 100], 300, 1),
    ]
    for f in (three_sum_multi, three_sum_multi_counting):
        for arr, t, exp in cases:
            assert f(arr, t) == exp, (f.__name__, arr, t, f(arr, t), exp)

    # Large all-zero input exercises the modulo path: C(3000, 3)
    big = [0] * 3000
    assert three_sum_multi(big, 0) == (3000 * 2999 * 2998 // 6) % MOD
    assert three_sum_multi_counting(big, 0) == (3000 * 2999 * 2998 // 6) % MOD

    random.seed(923)
    for _ in range(300):
        arr = [random.randint(0, 6) for _ in range(random.randint(3, 18))]
        t = random.randint(0, 18)
        b = _brute(arr, t)
        assert three_sum_multi(arr, t) == b
        assert three_sum_multi_counting(arr, t) == b

    print("All tests passed for 923. 3Sum With Multiplicity")

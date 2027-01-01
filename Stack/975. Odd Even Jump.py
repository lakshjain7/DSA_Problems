"""
975. Odd Even Jump
Difficulty: Hard
Topics: Array, Dynamic Programming, Stack, Monotonic Stack, Ordered Set

Problem
-------
You are given an integer array arr. From some starting index you can make a
series of jumps. The 1st, 3rd, 5th, ... jumps are odd-numbered jumps, and the
2nd, 4th, 6th, ... jumps are even-numbered jumps. The jumps are numbered, not
the indices.

You may jump forward from index i to index j (with i < j) as follows:
  - On odd-numbered jumps, jump to the index j such that arr[i] <= arr[j] and
    arr[j] is the smallest possible value. If there are several such j, jump
    to the smallest such index j.
  - On even-numbered jumps, jump to the index j such that arr[i] >= arr[j] and
    arr[j] is the largest possible value. If there are several such j, jump
    to the smallest such index j.
  - For some indices i there may be no legal jump.

A starting index is good if, starting from it, you can reach the end of the
array (index arr.length - 1) by jumping some number of times (possibly 0).

Return the number of good starting indices.

Example 1:
    Input: arr = [10,13,12,14,15]
    Output: 2
    Explanation: Only indices 3 and 4 are good.

Example 2:
    Input: arr = [2,3,1,1,4]
    Output: 3
    Explanation: Indices 1, 3 and 4 are good.

Example 3:
    Input: arr = [5,1,3,4,2]
    Output: 3
    Explanation: Indices 1, 2 and 4 are good.

Constraints:
    1 <= arr.length <= 2 * 10^4
    0 <= arr[i] < 10^5

Approach (sorted indices + monotonic stack)
-------------------------------------------
Each index has at most one odd and one even destination, so the work splits
into finding the destinations and then propagating reachability.

1. Destinations. For odd jumps, sort the indices by (value, index). In that
   order, everything after i has a value >= arr[i] (or an equal value and a
   larger index), and closer entries are preferable. So the odd destination
   of i is the first later entry whose index exceeds i: "next greater
   element" applied to indices. A stack with decreasing indices solves it;
   when j arrives, every smaller index on top is popped with destination j.

   For even jumps, sort by (-value, index) and repeat. The index stays
   ascending in both sorts, so ties resolve to the smallest index.

2. Reachability. Going right to left, let odd[i] / even[i] say whether the
   end is reachable from i when the next jump is odd / even:
       odd[i]  = even[odd_destination(i)]
       even[i] = odd[even_destination(i)]
   Both are True at the last index. Jumps only go forward, so the required
   values are already known. The first jump is odd, so the answer is the
   number of True entries in odd.

Complexity
----------
Time:  O(n log n) for sorting; the stack and the sweep are O(n)
Space: O(n)

Alternative (sorted list + binary search)
-----------------------------------------
Sweep right to left keeping the distinct values seen so far in sorted order,
plus a map from value to its latest (that is, leftmost) index. bisect finds
the smallest value >= arr[i] and the largest value <= arr[i] directly. This
is the TreeMap solution; with a Python list, insertion costs O(n), giving
O(n^2) worst-case time, though that shifting is fast in practice.
"""

import random
from bisect import bisect_left, insort
from typing import Dict, List, Optional


def _destinations(order: List[int]) -> List[Optional[int]]:
    """For each index, the first later entry of order with a larger index."""
    result: List[Optional[int]] = [None] * len(order)
    stack: List[int] = []  # indices, decreasing from bottom to top
    for j in order:
        while stack and stack[-1] < j:
            result[stack.pop()] = j
        stack.append(j)
    return result


def odd_even_jumps(arr: List[int]) -> int:
    """Monotonic stack over sorted indices: O(n log n)."""
    n = len(arr)
    # sorted() is stable, so equal values keep ascending index order.
    next_odd = _destinations(sorted(range(n), key=lambda i: arr[i]))
    next_even = _destinations(sorted(range(n), key=lambda i: -arr[i]))

    odd = [False] * n
    even = [False] * n
    odd[-1] = even[-1] = True
    for i in range(n - 2, -1, -1):
        up, down = next_odd[i], next_even[i]
        if up is not None:
            odd[i] = even[up]
        if down is not None:
            even[i] = odd[down]
    return sum(odd)


def odd_even_jumps_bisect(arr: List[int]) -> int:
    """Sorted distinct values plus binary search, sweeping from the right."""
    n = len(arr)
    odd = [False] * n
    even = [False] * n
    odd[-1] = even[-1] = True

    values = [arr[-1]]
    leftmost: Dict[int, int] = {arr[-1]: n - 1}
    for i in range(n - 2, -1, -1):
        x = arr[i]
        if x in leftmost:  # an equal value is the best target for both jumps
            j = leftmost[x]
            odd[i], even[i] = even[j], odd[j]
        else:
            pos = bisect_left(values, x)
            if pos < len(values):
                odd[i] = even[leftmost[values[pos]]]
            if pos > 0:
                even[i] = odd[leftmost[values[pos - 1]]]
            insort(values, x)
        leftmost[x] = i
    return sum(odd)


def _brute_force(arr: List[int]) -> int:
    """Direct simulation of the statement, used only for testing."""
    n = len(arr)
    good = 0
    for start in range(n):
        i, is_odd = start, True
        while i < n - 1:
            if is_odd:
                options = [(arr[j], j) for j in range(i + 1, n) if arr[j] >= arr[i]]
            else:
                options = [(-arr[j], j) for j in range(i + 1, n) if arr[j] <= arr[i]]
            if not options:
                break
            i = min(options)[1]
            is_odd = not is_odd
        good += i == n - 1
    return good


if __name__ == "__main__":
    cases = [
        ([10, 13, 12, 14, 15], 2),
        ([2, 3, 1, 1, 4], 3),
        ([5, 1, 3, 4, 2], 3),
        ([7], 1),               # already at the end
        ([1, 2], 2),
        ([2, 1], 1),            # the first jump must go up or stay equal
        ([4, 4, 4, 4], 4),      # equal values allow both kinds of jump
        ([5, 4, 3, 2, 1], 1),   # strictly decreasing
        ([1, 2, 3, 4, 5], 2),   # strictly increasing
    ]
    for solve in (odd_even_jumps, odd_even_jumps_bisect):
        for arr, expected in cases:
            assert solve(arr) == expected, (solve.__name__, arr)

    # Randomised comparison with the brute force.
    rng = random.Random(975)
    for _ in range(2000):
        arr = [rng.randint(0, 8) for _ in range(rng.randint(1, 12))]
        expected = _brute_force(arr)
        assert odd_even_jumps(arr) == expected, arr
        assert odd_even_jumps_bisect(arr) == expected, arr

    # Maximum-size input: both methods must agree.
    big = [rng.randrange(10**5) for _ in range(2 * 10**4)]
    assert odd_even_jumps(big) == odd_even_jumps_bisect(big)

    print("All tests passed for 975. Odd Even Jump")

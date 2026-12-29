"""
1751. Maximum Number of Events That Can Be Attended II
Difficulty: Hard
Topics: Array, Binary Search, Dynamic Programming, Sorting

Problem
-------
You are given an array events where events[i] = [startDay, endDay, value], and
an integer k. Event i starts on startDay, ends on endDay, and attending it
yields value. You can attend at most k events in total.

You can attend only one event at a time, and an attended event must be attended
in full. The end day is inclusive, so you cannot attend two events when one
starts on the same day the other ends.

Return the maximum sum of values you can receive.

Example 1:
    Input:  events = [[1,2,4],[3,4,3],[2,3,1]], k = 2
    Output: 7
    Explanation: Attend events 0 and 1 for a total of 4 + 3 = 7.

Example 2:
    Input:  events = [[1,2,4],[3,4,3],[2,3,10]], k = 2
    Output: 10
    Explanation: Event 2 alone is best. It overlaps both others, and you do not
                 have to attend k events.

Example 3:
    Input:  events = [[1,1,1],[2,2,2],[3,3,3],[4,4,4]], k = 3
    Output: 9
    Explanation: No events overlap, but only 3 can be attended: 2 + 3 + 4 = 9.

Constraints:
    - 1 <= k <= events.length
    - 1 <= k * events.length <= 10^6
    - 1 <= startDay <= endDay <= 10^9
    - 1 <= value <= 10^6

Approach (sort by end day + binary search + DP)
-----------------------------------------------
This is weighted interval scheduling with an extra limit on the event count.

Sort events by end day and let dp[j][i] be the best value using at most j of
the first i events. For the i-th event there are two choices:
    - Skip it:   dp[j][i - 1]
    - Attend it: value + dp[j - 1][p], where p is the number of events that end
      strictly before this one starts
Because the events are sorted by end day, those p compatible events are exactly
the first p, and bisect_left(ends, start) finds p. The value p does not depend
on j, so it is computed once per event. Layer j needs only layer j - 1, so two
rows are enough.

A greedy choice does not work here: a high-value event may block two events
whose combined value is higher, and the reverse is also possible.

Complexity
----------
Bottom-up: Time O(n log n + n * k), Space O(n)
Top-down:  Time O(n log n + n * k), Space O(n * k)
"""

from bisect import bisect_left, bisect_right
from functools import lru_cache
from typing import List


def max_value(events: List[List[int]], k: int) -> int:
    """Bottom-up DP with two rolling rows."""
    ordered = sorted(events, key=lambda event: event[1])
    ends = [end for _, end, _ in ordered]
    # compatible[i] = number of events ending strictly before event i starts
    compatible = [bisect_left(ends, start) for start, _, _ in ordered]

    n = len(ordered)
    prev = [0] * (n + 1)  # best values using at most j - 1 events
    for _ in range(k):
        curr = [0] * (n + 1)
        for i, (_, _, value) in enumerate(ordered):
            curr[i + 1] = max(curr[i], value + prev[compatible[i]])
        if curr == prev:
            break  # allowing more events no longer helps
        prev = curr

    return prev[n]


def max_value_top_down(events: List[List[int]], k: int) -> int:
    """
    Alternative: memoized recursion over events sorted by start day. Recursion
    depth can reach n, so prefer the bottom-up version for large inputs.
    """
    ordered = sorted(events)
    starts = [start for start, _, _ in ordered]
    n = len(ordered)
    # following[i] = first event that starts strictly after event i ends
    following = [bisect_right(starts, end) for _, end, _ in ordered]

    @lru_cache(maxsize=None)
    def best(i: int, remaining: int) -> int:
        if i == n or remaining == 0:
            return 0
        skip = best(i + 1, remaining)
        attend = ordered[i][2] + best(following[i], remaining - 1)
        return max(skip, attend)

    return best(0, k)


if __name__ == "__main__":
    import random
    from itertools import combinations

    def brute_force(events: List[List[int]], k: int) -> int:
        best = 0
        for size in range(1, k + 1):
            for chosen in combinations(sorted(events), size):
                if all(a[1] < b[0] for a, b in zip(chosen, chosen[1:])):
                    best = max(best, sum(event[2] for event in chosen))
        return best

    cases = [
        ([[1, 2, 4], [3, 4, 3], [2, 3, 1]], 2, 7),
        ([[1, 2, 4], [3, 4, 3], [2, 3, 10]], 2, 10),
        ([[1, 1, 1], [2, 2, 2], [3, 3, 3], [4, 4, 4]], 3, 9),
        ([[5, 5, 8]], 1, 8),  # single event
        ([[1, 3, 5], [3, 5, 6]], 2, 6),  # shared boundary day is a conflict
        ([[1, 3, 5], [4, 5, 6]], 2, 11),  # consecutive days are fine
        ([[1, 9, 2], [1, 9, 7], [1, 9, 4]], 3, 7),  # identical intervals
        ([[1, 10**9, 10**6]], 1, 10**6),  # extreme values
    ]
    for solve in (max_value, max_value_top_down):
        for events, k, expected in cases:
            assert solve(events, k) == expected, (solve.__name__, events, k)

    # Both solutions must agree with brute force on small random inputs.
    rng = random.Random(1751)
    for _ in range(300):
        events = []
        for _ in range(rng.randint(1, 8)):
            start = rng.randint(1, 12)
            events.append([start, start + rng.randint(0, 4), rng.randint(1, 20)])
        k = rng.randint(1, len(events))
        expected = brute_force(events, k)
        assert max_value(events, k) == expected, (events, k)
        assert max_value_top_down(events, k) == expected, (events, k)

    print("All tests passed!")

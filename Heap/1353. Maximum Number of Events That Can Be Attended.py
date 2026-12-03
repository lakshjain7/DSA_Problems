"""
1353. Maximum Number of Events That Can Be Attended
Difficulty: Medium
Topics: Array, Greedy, Sorting, Heap (Priority Queue)

Problem:
You are given an array of events where events[i] = [startDay_i, endDay_i]. Every event
i starts at startDay_i and ends at endDay_i.

You can attend an event i at any day d where startDay_i <= d <= endDay_i. You can only
attend one event at any time d.

Return the maximum number of events you can attend.

Example 1:
    Input: events = [[1,2],[2,3],[3,4]]
    Output: 3
    Explanation: Attend event 1 on day 1, event 2 on day 2, event 3 on day 3.

Example 2:
    Input: events = [[1,2],[2,3],[3,4],[1,2]]
    Output: 4

Constraints:
    1 <= events.length <= 10^5
    events[i].length == 2
    1 <= startDay_i <= endDay_i <= 10^5

Approach (sweep days + min-heap of end days — "earliest deadline first"):
    Sort events by start day. Sweep day by day:
      1. Push the end day of every event that has started (start <= day) into a min-heap.
      2. Pop events whose end < day — they expired and can never be attended.
      3. If the heap is non-empty, attend the event ending soonest (pop it), count += 1.
    To avoid iterating over empty days, when the heap is empty jump `day` directly to
    the next event's start.

    Why greedy is optimal (exchange argument): on any day, among the available events,
    attending the one with the earliest deadline never hurts. If an optimal schedule
    attends some other event e' today and the earliest-deadline event e later (or never),
    swapping them keeps e' feasible (its deadline is >= e's) and is at least as good.

Complexity:
    Time:  O(n log n) — sort + each event pushed/popped once; days visited are bounded
           by n + (max day) but with the jump each loop iteration either pops or pushes.
    Space: O(n) — heap.
"""

import heapq
from typing import List


class Solution:
    def maxEvents(self, events: List[List[int]]) -> int:
        events.sort()
        heap: List[int] = []
        i, n, day, attended = 0, len(events), 0, 0

        while i < n or heap:
            if not heap:
                day = max(day, events[i][0])  # skip idle days
            while i < n and events[i][0] <= day:
                heapq.heappush(heap, events[i][1])
                i += 1
            while heap and heap[0] < day:  # drop expired events
                heapq.heappop(heap)
            if heap:
                heapq.heappop(heap)
                attended += 1
                day += 1
        return attended

    # Alternative: greedy by end day + union-find "next free day".
    # Sort by end; for each event take the earliest free day >= start using DSU with
    # path compression (find(d) returns the smallest free day >= d). If that day <= end,
    # attend and mark it used by linking d -> d+1. ~O(n log n) for the sort.
    def maxEventsDSU(self, events: List[List[int]]) -> int:
        max_day = max(e for _, e in events) + 2
        parent = list(range(max_day))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        attended = 0
        for s, e in sorted(events, key=lambda ev: ev[1]):
            d = find(s)
            if d <= e:
                attended += 1
                parent[d] = d + 1
        return attended


def _brute(events: List[List[int]]) -> int:
    # Max bipartite matching events -> days (Kuhn's algorithm); fine for tiny inputs.
    match_day = {}

    def try_assign(i: int, seen: set) -> bool:
        s, e = events[i]
        for d in range(s, e + 1):
            if d in seen:
                continue
            seen.add(d)
            if d not in match_day or try_assign(match_day[d], seen):
                match_day[d] = i
                return True
        return False

    return sum(try_assign(i, set()) for i in range(len(events)))


if __name__ == "__main__":
    import random

    s = Solution()
    cases = [
        ([[1, 2], [2, 3], [3, 4]], 3),
        ([[1, 2], [2, 3], [3, 4], [1, 2]], 4),
        ([[1, 1]], 1),
        ([[1, 1], [1, 1], [1, 1]], 1),
        ([[1, 4], [4, 4], [2, 2], [3, 4], [1, 1]], 4),
        ([[1, 100000]], 1),
        ([[1, 2], [1, 2], [1, 2]], 2),
        ([[1, 5], [1, 5], [1, 5], [2, 3], [2, 3]], 5),
        ([[1, 2], [10, 11], [10, 11], [10, 11]], 3),  # gap between events
    ]
    for ev, expected in cases:
        assert s.maxEvents([e[:] for e in ev]) == expected, (ev, "heap")
        assert s.maxEventsDSU([e[:] for e in ev]) == expected, (ev, "dsu")

    for _ in range(400):
        ev = []
        for _ in range(random.randint(1, 10)):
            a = random.randint(1, 10)
            ev.append([a, random.randint(a, 12)])
        exp = _brute(ev)
        assert s.maxEvents([e[:] for e in ev]) == exp, ev
        assert s.maxEventsDSU([e[:] for e in ev]) == exp, ev

    print("All tests passed for 1353. Maximum Number of Events That Can Be Attended")

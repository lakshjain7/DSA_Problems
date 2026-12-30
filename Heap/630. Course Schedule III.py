"""
630. Course Schedule III
Difficulty: Hard
Topics: Array, Greedy, Sorting, Heap (Priority Queue)

Problem
-------
There are n online courses. courses[i] = [duration_i, lastDay_i] means course i
takes duration_i consecutive days and must be finished on or before lastDay_i.
You start on day 1 and cannot take two or more courses at the same time.

Return the maximum number of courses you can take.

Example 1:
    Input:  [[100,200],[200,1300],[1000,1250],[2000,3200]]
    Output: 3
    Explanation: Take course 1 (ends day 100), course 3 (ends day 1100), then
    course 2 (ends day 1300). Course 4 would end on day 3300, past day 3200.

Example 2:
    Input:  [[1,2]]
    Output: 1

Example 3:
    Input:  [[3,2],[4,3]]
    Output: 0

Constraints:
    1 <= courses.length <= 10^4
    1 <= duration_i, lastDay_i <= 10^4

Approach: sort by deadline + max-heap with replacement
------------------------------------------------------
1. Any feasible set of courses can be taken in deadline order (exchange
   argument: swapping two adjacent out-of-order courses never causes a missed
   deadline). So process the courses sorted by lastDay.
2. Tentatively take each course, adding its duration to the running total and
   to a max-heap.
3. If the total now exceeds the current deadline, drop the longest course taken
   so far (possibly the current one).

Why dropping the longest works: before adding the course, the schedule was
feasible. Removing the longest course leaves a total no larger than before, so
the schedule is feasible again, and the count is unchanged from the previous
step. Among all selections of that size, it also has the smallest total time,
which leaves the most room for later courses.

Complexity
----------
    Time:  O(n log n) - sorting, plus at most one push and one pop per course.
    Space: O(n) - the sorted copy and the heap.

Alternative: dynamic programming
--------------------------------
After sorting by deadline, let dp[k] be the minimum total time needed to finish
k courses. For each course, update k from high to low (as in 0/1 knapsack):
    dp[k] = min(dp[k], dp[k-1] + duration)  if dp[k-1] + duration <= lastDay
This takes O(n^2) time and O(n) space. It is slower, but useful for checking
the greedy solution.
"""

import heapq
from typing import List


def schedule_course(courses: List[List[int]]) -> int:
    """Greedy with a max-heap of the durations taken."""
    taken: List[int] = []  # negated durations, since heapq is a min-heap
    total = 0

    for duration, last_day in sorted(courses, key=lambda course: course[1]):
        heapq.heappush(taken, -duration)
        total += duration
        if total > last_day:
            total += heapq.heappop(taken)  # adds a negative: drops the longest

    return len(taken)


def schedule_course_dp(courses: List[List[int]]) -> int:
    """O(n^2) DP: dp[k] = minimum total time to finish k courses."""
    n = len(courses)
    dp = [0] + [float("inf")] * n

    for duration, last_day in sorted(courses, key=lambda course: course[1]):
        for k in range(n, 0, -1):
            finish = dp[k - 1] + duration
            if finish <= last_day and finish < dp[k]:
                dp[k] = finish

    return max(k for k in range(n + 1) if dp[k] != float("inf"))


if __name__ == "__main__":
    import random

    cases = [
        ([[100, 200], [200, 1300], [1000, 1250], [2000, 3200]], 3),  # Example 1
        ([[1, 2]], 1),                                               # Example 2
        ([[3, 2], [4, 3]], 0),                                       # Example 3
        ([[5, 5]], 1),                                 # Finishes exactly on time
        ([[5, 5], [4, 6], [2, 6]], 2),                 # Long course is replaced
        ([[1, 3], [1, 3], [1, 3], [1, 3]], 3),         # Identical courses
        ([[10, 10], [1, 11], [1, 12], [1, 13]], 4),    # Everything fits
        ([[7, 17], [3, 12], [10, 20], [9, 10], [5, 20], [10, 19], [4, 18]], 4),
    ]

    for solve in (schedule_course, schedule_course_dp):
        for courses, expected in cases:
            result = solve(courses)
            assert result == expected, (solve.__name__, courses, result, expected)

    # Cross-check the greedy solution against the DP on random inputs
    rng = random.Random(630)
    for _ in range(500):
        courses = [
            [rng.randint(1, 10), rng.randint(1, 30)] for _ in range(rng.randint(1, 9))
        ]
        assert schedule_course(courses) == schedule_course_dp(courses), courses

    print("All tests passed!")

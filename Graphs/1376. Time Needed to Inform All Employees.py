"""
1376. Time Needed to Inform All Employees
Difficulty: Medium
Topics: Tree, Depth-First Search, Breadth-First Search

Problem:
A company has n employees with a unique ID for each employee from 0 to n - 1.
The head of the company is the one with headID.

Each employee has one direct manager given in the manager array where
manager[i] is the direct manager of the i-th employee, manager[headID] = -1.
Also, it is guaranteed that the subordination relationships have a tree
structure.

The head of the company wants to inform all the company employees of an urgent
piece of news. He will inform his direct subordinates, and they will inform
their subordinates, and so on until all employees know about the urgent news.

The i-th employee needs informTime[i] minutes to inform all of his direct
subordinates (i.e., after informTime[i] minutes, all his direct subordinates
can start spreading the news).

Return the number of minutes needed to inform all the employees about the
urgent news.

Example 1:
    Input: n = 1, headID = 0, manager = [-1], informTime = [0]
    Output: 0

Example 2:
    Input: n = 6, headID = 2, manager = [2,2,-1,2,2,2],
           informTime = [0,0,1,0,0,0]
    Output: 1

Constraints:
    1 <= n <= 10^5
    0 <= headID < n
    manager.length == n
    0 <= manager[i] < n
    manager[headID] == -1
    informTime.length == n
    0 <= informTime[i] <= 1000
    informTime[i] == 0 if employee i has no subordinates.
    It is guaranteed that all the employees can be informed.

Approach (BFS over the org tree):
    Build adjacency lists manager -> subordinates. Start BFS from headID with
    time 0. When an employee u learns the news at time t, each subordinate v
    learns it at t + informTime[u]. The answer is the maximum time at which
    any employee is informed, i.e. the longest weighted root-to-leaf path.

    Why it works: the structure is a tree, so each employee is informed along
    exactly one path from the head; the total time is the max over all such
    paths. BFS (iterative) avoids recursion-depth limits on a chain of 1e5.

Complexity:
    Time:  O(n)   — each employee visited once
    Space: O(n)   — adjacency list + queue

Alternative (memoised bottom-up walk, no adjacency list):
    For each employee, walk up the manager chain summing informTime of the
    managers, caching each employee's total time so each node is resolved
    once. Also O(n) time / O(n) space.
"""
from collections import deque
from typing import List


def num_of_minutes(n: int, headID: int, manager: List[int], informTime: List[int]) -> int:
    children: List[List[int]] = [[] for _ in range(n)]
    for emp, boss in enumerate(manager):
        if boss != -1:
            children[boss].append(emp)

    best = 0
    queue = deque([(headID, 0)])
    while queue:
        u, t = queue.popleft()
        best = max(best, t)
        nt = t + informTime[u]
        for v in children[u]:
            queue.append((v, nt))
    return best


def num_of_minutes_upward(n: int, headID: int, manager: List[int], informTime: List[int]) -> int:
    time = [-1] * n
    time[headID] = 0
    for start in range(n):
        # collect the unresolved chain up to the first resolved ancestor
        path = []
        cur = start
        while time[cur] == -1:
            path.append(cur)
            cur = manager[cur]
        # resolve top-down
        for emp in reversed(path):
            time[emp] = time[manager[emp]] + informTime[manager[emp]]
    return max(time)


if __name__ == "__main__":
    for f in (num_of_minutes, num_of_minutes_upward):
        assert f(1, 0, [-1], [0]) == 0
        assert f(6, 2, [2, 2, -1, 2, 2, 2], [0, 0, 1, 0, 0, 0]) == 1
        # chain 0 -> 1 -> 2 -> 3
        assert f(4, 0, [-1, 0, 1, 2], [1, 2, 3, 0]) == 6
        # unbalanced: deep cheap branch vs shallow expensive branch
        assert f(5, 0, [-1, 0, 0, 1, 3], [1, 1, 0, 1, 0]) == 3
        assert f(3, 1, [1, -1, 1], [0, 10, 0]) == 10
        # long chain (recursion-safe)
        N = 100000
        assert f(N, 0, [-1] + list(range(N - 1)), [1] * (N - 1) + [0]) == N - 1
    print("All tests passed for 1376. Time Needed to Inform All Employees")

"""
1882. Process Tasks Using Servers
Difficulty: Medium
Topics: Array, Heap (Priority Queue), Simulation

Problem
-------
You are given two 0-indexed integer arrays `servers` and `tasks` of lengths
n and m respectively. servers[i] is the weight of the i-th server, and
tasks[j] is the time needed to process the j-th task in seconds.

Tasks are assigned to the servers using a task queue. Initially, all servers
are free, and the queue is empty.

At second j, the j-th task is inserted into the queue (starting with the 0th
task being inserted at second 0). As long as there are free servers and the
queue is not empty, the task in the front of the queue will be assigned to a
free server with the smallest weight, and in case of a tie, it is assigned to
a free server with the smallest index.

If there are no free servers and the queue is not empty, we wait until a
server becomes free and immediately assign the next task. If multiple
servers become free at the same time, then multiple tasks from the queue
will be assigned in order of insertion following the weight and index
priorities above.

A server that is assigned task j at second t will be free again at second
t + tasks[j].

Build an array `ans` of length m, where ans[j] is the index of the server
the j-th task will be assigned to. Return the array ans.

Example 1:
    Input: servers = [3,3,2], tasks = [1,2,3,2,1,2]
    Output: [2,2,0,2,1,2]

Example 2:
    Input: servers = [5,1,4,3,2], tasks = [2,1,2,4,5,2,1]
    Output: [1,4,1,4,1,3,2]

Constraints:
    servers.length == n, tasks.length == m
    1 <= n, m <= 2 * 10^5
    1 <= servers[i], tasks[j] <= 2 * 10^5

Approach — Two heaps (free servers / busy servers)
--------------------------------------------------
    free: min-heap of (weight, index)              — who is available now
    busy: min-heap of (free_time, weight, index)   — who becomes free when

Process tasks in order. Task j cannot start before second j, and it cannot
start before some server is free. So for task j:

  1. t = max(t, j) — the clock never goes backwards: if an earlier task
     had to wait until second 7, task j cannot start before 7 either, even
     if j < 7 (it was sitting in the queue behind it). If no server is
     free, fast-forward t to busy[0].free_time (the earliest moment any
     server frees up).
  2. Move every busy server with free_time <= t back into `free`.
  3. Pop the best (weight, index) from `free`, record its index, and push
     it to busy with free_time = t + tasks[j].

Because tasks are FIFO and each task's effective start time is
max(j, previous start, earliest free time), handling them one by one in index order is
exactly the queue semantics described. Ties among servers freeing at the
same instant are resolved by moving them all into `free` first, so the
(weight, index) ordering decides.

Complexity
----------
Time:  O((n + m) log n) — each task does O(1) amortised heap moves.
Space: O(n) for the two heaps (plus O(m) for the answer).
"""

import heapq
from typing import List


def assign_tasks(servers: List[int], tasks: List[int]) -> List[int]:
    free = [(w, i) for i, w in enumerate(servers)]
    heapq.heapify(free)
    busy: List[tuple] = []  # (free_time, weight, index)
    ans = []
    t = 0  # current clock; never moves backwards

    for j, dur in enumerate(tasks):
        t = max(t, j)
        if not free:
            t = max(t, busy[0][0])  # wait for the first server to free up
        while busy and busy[0][0] <= t:
            _, w, i = heapq.heappop(busy)
            heapq.heappush(free, (w, i))
        w, i = heapq.heappop(free)
        ans.append(i)
        heapq.heappush(busy, (t + dur, w, i))
    return ans


# ---------------------------------------------------------------------------
# Alternative — literal second-by-second queue simulation (reference only)
# ---------------------------------------------------------------------------
# Advances a clock one second at a time with an explicit FIFO queue and a
# linear scan for the best free server. O(T * n) where T is the finishing
# time — far too slow for the limits, but a direct reading of the statement
# that is useful to cross-check the heap solution.
def assign_tasks_simulation(servers: List[int], tasks: List[int]) -> List[int]:
    from collections import deque
    n, m = len(servers), len(tasks)
    free_at = [0] * n
    ans = [-1] * m
    queue: deque = deque()
    t, nxt, done = 0, 0, 0
    while done < m:
        if nxt < m and nxt <= t:
            queue.append(nxt)
            nxt += 1
            continue  # insert every task due at this second first
        while queue:
            best = -1
            for i in range(n):
                if free_at[i] <= t and (
                    best == -1 or (servers[i], i) < (servers[best], best)
                ):
                    best = i
            if best == -1:
                break
            j = queue.popleft()
            ans[j] = best
            free_at[best] = t + tasks[j]
            done += 1
        t += 1
    return ans


if __name__ == "__main__":
    for f in (assign_tasks, assign_tasks_simulation):
        assert f([3, 3, 2], [1, 2, 3, 2, 1, 2]) == [2, 2, 0, 2, 1, 2]
        assert f([5, 1, 4, 3, 2], [2, 1, 2, 4, 5, 2, 1]) == [1, 4, 1, 4, 1, 3, 2]
        # single server handles everything
        assert f([7], [3, 1, 2]) == [0, 0, 0]
        # equal weights -> smallest index wins
        assert f([1, 1, 1], [10, 10, 10, 1]) == [0, 1, 2, 0]
        # more servers than tasks
        assert f([4, 2, 9, 1], [5]) == [3]
        # several servers free at the same instant: weight order decides
        assert f([2, 1], [5, 5, 1, 1]) == [1, 0, 1, 1]
        # clock must not rewind: a queued task starts no earlier than the
        # task ahead of it, even if a server freed up "in the past"
        assert f([4, 1, 3], [3, 6, 5, 6, 5, 5, 6, 5, 1]) == [1, 2, 0, 1, 2, 0, 1, 2, 0]

    import random
    random.seed(1882)
    for _ in range(500):
        n = random.randint(1, 5)
        m = random.randint(1, 12)
        servers = [random.randint(1, 4) for _ in range(n)]
        tasks = [random.randint(1, 6) for _ in range(m)]
        assert assign_tasks(servers, tasks) == assign_tasks_simulation(
            servers, tasks
        ), (servers, tasks)

    print("All tests passed for 1882. Process Tasks Using Servers")

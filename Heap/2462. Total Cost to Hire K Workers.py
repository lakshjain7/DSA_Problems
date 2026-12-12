"""
2462. Total Cost to Hire K Workers
Difficulty: Medium
Topics: Array, Two Pointers, Heap (Priority Queue), Simulation

Problem:
You are given a 0-indexed integer array `costs` where costs[i] is the cost of
hiring the i-th worker. You are also given two integers `k` and `candidates`.
We want to hire exactly k workers according to the following rules:

- You will run k sessions and hire exactly one worker in each session.
- In each hiring session, choose the worker with the lowest cost from either
  the first `candidates` workers or the last `candidates` workers. Break the
  tie by the smallest index.
    - For example, if costs = [3,2,7,7,1,2] and candidates = 2, then in the
      first hiring session, we will choose the 4th worker because they have
      the lowest cost [3,2,7,7,1,2].
    - In the second hiring session, we will choose the 1st worker because they
      have the same lowest cost as the 4th worker but they have the smallest
      index [3,2,7,7,2]. Please note that the indexing may be changed in the
      process.
- If there are fewer than `candidates` workers remaining, choose the worker
  with the lowest cost among them. Break the tie by the smallest index.
- A worker can only be chosen once.

Return the total cost to hire exactly k workers.

Example 1:
    Input: costs = [17,12,10,2,7,2,11,20,8], k = 3, candidates = 4
    Output: 11
    Explanation: Hire worker with cost 2 (index 3), then 2 (index 5), then 7.
    Total = 2 + 2 + 7 = 11.

Example 2:
    Input: costs = [1,2,4,1], k = 3, candidates = 3
    Output: 4
    Explanation: Hire 1 (index 0), then 1 (index 3), then 2. Total = 4.

Constraints:
    1 <= costs.length <= 10^5
    1 <= costs[i] <= 10^5
    1 <= k, candidates <= costs.length

Approach (Two heaps + two pointers):
    Keep a min-heap for the left candidate pool and one for the right pool.
    Pointers `lo` and `hi` mark the next unseen worker from each side; fill
    each heap up to `candidates` workers without letting lo cross hi, so no
    worker ever sits in both heaps.
    Each session compare the tops of both heaps. Ties go to the left heap,
    because every index in the left pool is smaller than every index in the
    right pool. Pop the winner, add its cost, and refill that side by one
    worker (if lo <= hi). When one heap is empty, take from the other.

    Why it works: the two heaps always hold exactly the current "first
    candidates" and "last candidates" remaining workers (or all remaining
    workers once the pools meet), so the min over both tops is exactly the
    worker the rules select.

Complexity:
    Time:  O((candidates + k) log candidates)
    Space: O(candidates)

Alternative: a single heap of (cost, index) tuples. Tuple ordering gives
the cost/index tie-break for free; same complexity.
"""
import heapq
from typing import List


def total_cost(costs: List[int], k: int, candidates: int) -> int:
    n = len(costs)
    left: List[int] = []
    right: List[int] = []
    lo, hi = 0, n - 1

    while len(left) < candidates and lo <= hi:
        heapq.heappush(left, costs[lo])
        lo += 1
    while len(right) < candidates and lo <= hi:
        heapq.heappush(right, costs[hi])
        hi -= 1

    total = 0
    for _ in range(k):
        if right and (not left or right[0] < left[0]):
            total += heapq.heappop(right)
            if lo <= hi:
                heapq.heappush(right, costs[hi])
                hi -= 1
        else:
            total += heapq.heappop(left)
            if lo <= hi:
                heapq.heappush(left, costs[lo])
                lo += 1
    return total


def total_cost_single_heap(costs: List[int], k: int, candidates: int) -> int:
    """Alternative: one heap of (cost, index); index encodes the tie-break."""
    n = len(costs)
    heap: List[tuple] = []
    lo, hi = 0, n - 1
    for _ in range(candidates):
        if lo <= hi:
            heap.append((costs[lo], lo)); lo += 1
    for _ in range(candidates):
        if lo <= hi:
            heap.append((costs[hi], hi)); hi -= 1
    heapq.heapify(heap)

    total = 0
    for _ in range(k):
        cost, idx = heapq.heappop(heap)
        total += cost
        if lo <= hi:
            if idx < lo:  # came from the left pool
                heapq.heappush(heap, (costs[lo], lo)); lo += 1
            else:
                heapq.heappush(heap, (costs[hi], hi)); hi -= 1
    return total


def _brute(costs: List[int], k: int, candidates: int) -> int:
    arr = list(enumerate(costs))
    total = 0
    for _ in range(k):
        if len(arr) <= 2 * candidates:
            pool = range(len(arr))
        else:
            pool = list(range(candidates)) + list(range(len(arr) - candidates, len(arr)))
        best = min(pool, key=lambda i: (arr[i][1], i))
        total += arr[best][1]
        arr.pop(best)
    return total


if __name__ == "__main__":
    import random

    for fn in (total_cost, total_cost_single_heap):
        assert fn([17, 12, 10, 2, 7, 2, 11, 20, 8], 3, 4) == 11
        assert fn([1, 2, 4, 1], 3, 3) == 4
        assert fn([5], 1, 1) == 5
        assert fn([3, 2, 7, 7, 1, 2], 2, 2) == 3
        assert fn([2, 2, 2, 2], 4, 1) == 8
        assert fn([10, 1, 1, 10], 4, 4) == 22  # pools overlap fully

    random.seed(7)
    for _ in range(500):
        n = random.randint(1, 15)
        costs = [random.randint(1, 6) for _ in range(n)]
        k = random.randint(1, n)
        c = random.randint(1, n)
        expected = _brute(costs, k, c)
        assert total_cost(costs, k, c) == expected, (costs, k, c)
        assert total_cost_single_heap(costs, k, c) == expected, (costs, k, c)

    print("All tests passed for 2462. Total Cost to Hire K Workers")

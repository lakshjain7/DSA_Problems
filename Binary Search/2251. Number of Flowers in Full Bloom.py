"""
2251. Number of Flowers in Full Bloom
Difficulty: Hard
Topics: Array, Hash Table, Binary Search, Sorting, Prefix Sum, Ordered Set

Problem:
You are given a 0-indexed 2D integer array flowers, where
flowers[i] = [start_i, end_i] means the ith flower will be in full bloom from
start_i to end_i (inclusive). You are also given a 0-indexed integer array
people of size n, where people[i] is the time that the ith person will arrive
to see the flowers.

Return an integer array answer of size n, where answer[i] is the number of
flowers that are in full bloom when the ith person arrives.

Example 1:
    Input: flowers = [[1,6],[3,7],[9,12],[4,13]], people = [2,3,7,11]
    Output: [1,2,2,2]
    Explanation: For each person, we return the number of flowers in full
    bloom during their arrival.

Example 2:
    Input: flowers = [[1,10],[3,3]], people = [3,3,2]
    Output: [2,2,1]

Constraints:
    1 <= flowers.length <= 5 * 10^4
    flowers[i].length == 2
    1 <= start_i <= end_i <= 10^9
    1 <= people.length <= 5 * 10^4
    1 <= people[i] <= 10^9

Approach (two sorted arrays + binary search):
A flower [s, e] is blooming at time t exactly when s <= t and e >= t.
Equivalently:

    blooming(t) = #{flowers with start <= t} - #{flowers with end < t}

Every flower that has ended before t also started before t, so the
subtraction removes exactly the flowers that are already gone. Sort all start
times and all end times separately. Then for each person:
    started = bisect_right(starts, t)   # start <= t
    ended   = bisect_left(ends, t)      # end < t (end == t still blooms)
    answer  = started - ended

The bisect_right/bisect_left choice encodes the inclusive endpoints, and that
is where off-by-one bugs usually sneak in.

Complexity:
    Time:  O((m + n) log m), with m = len(flowers) and n = len(people).
    Space: O(m) for the two sorted arrays (O(n) for the output).

Alternative (offline sweep with a min-heap):
Sort the people by arrival time and the flowers by start. Sweep through the
people in order: push the end times of flowers that started at or before t
onto a min-heap, and pop end times that are < t. The heap size is the answer.
This is O((m + n) log m) as well. A third option is a difference map
(+1 at s, -1 at e+1) plus prefix sums over sorted keys, then a binary search
per person.
"""
import heapq
from bisect import bisect_left, bisect_right
from typing import List


def full_bloom_flowers(flowers: List[List[int]], people: List[int]) -> List[int]:
    starts = sorted(s for s, _ in flowers)
    ends = sorted(e for _, e in flowers)
    return [bisect_right(starts, t) - bisect_left(ends, t) for t in people]


def full_bloom_flowers_heap(flowers: List[List[int]], people: List[int]) -> List[int]:
    """Alternative: offline sweep with a min-heap of end times."""
    flowers = sorted(flowers)
    order = sorted(range(len(people)), key=lambda i: people[i])
    ans = [0] * len(people)
    heap: List[int] = []
    i = 0
    for idx in order:
        t = people[idx]
        while i < len(flowers) and flowers[i][0] <= t:
            heapq.heappush(heap, flowers[i][1])
            i += 1
        while heap and heap[0] < t:
            heapq.heappop(heap)
        ans[idx] = len(heap)
    return ans


if __name__ == "__main__":
    import random

    cases = [
        ([[1, 6], [3, 7], [9, 12], [4, 13]], [2, 3, 7, 11], [1, 2, 2, 2]),
        ([[1, 10], [3, 3]], [3, 3, 2], [2, 2, 1]),
        ([[1, 1]], [1], [1]),
        ([[1, 1]], [2], [0]),
        ([[5, 5]], [4, 5, 6], [0, 1, 0]),           # inclusive endpoints
        ([[1, 10 ** 9]], [1, 10 ** 9, 500], [1, 1, 1]),
        ([[2, 3], [2, 3], [2, 3]], [1, 2, 3, 4], [0, 3, 3, 0]),
    ]
    for fl, pp, exp in cases:
        assert full_bloom_flowers(fl, pp) == exp, (fl, pp, full_bloom_flowers(fl, pp))
        assert full_bloom_flowers_heap(fl, pp) == exp, (fl, pp)

    for _ in range(300):
        fl = []
        for _ in range(random.randint(1, 10)):
            a = random.randint(1, 15)
            fl.append([a, random.randint(a, 15)])
        pp = [random.randint(1, 16) for _ in range(random.randint(1, 10))]
        brute = [sum(s <= t <= e for s, e in fl) for t in pp]
        assert full_bloom_flowers(fl, pp) == brute
        assert full_bloom_flowers_heap(fl, pp) == brute

    print("All tests passed for 2251.")

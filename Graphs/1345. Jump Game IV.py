"""
1345. Jump Game IV
Difficulty: Hard
Topics: Array, Hash Table, Breadth-First Search

Problem:
Given an array of integers `arr`, you are initially positioned at the first
index of the array.

In one step you can jump from index i to index:
    - i + 1 where: i + 1 < arr.length.
    - i - 1 where: i - 1 >= 0.
    - j where: arr[i] == arr[j] and i != j.

Return the minimum number of steps to reach the last index of the array.
Notice that you can not jump outside of the array at any time.

Example 1:
    Input: arr = [100,-23,-23,404,100,23,23,23,3,404]
    Output: 3
    Explanation: You need three jumps from index 0 --> 4 --> 3 --> 9.

Example 2:
    Input: arr = [7]
    Output: 0
    Explanation: Start index is the last index. You do not need to jump.

Example 3:
    Input: arr = [7,6,9,6,9,6,9,7]
    Output: 1
    Explanation: You can jump directly from index 0 to index 7.

Constraints:
    1 <= arr.length <= 5 * 10^4
    -10^8 <= arr[i] <= 10^8

Approach (BFS with "consume the value bucket" pruning):
    Indices are nodes in an unweighted graph; BFS from index 0 gives the
    shortest path. The catch: equal-value edges form cliques — an array of
    50,000 identical values has ~n^2 edges, which would TLE.
    Fix: group indices by value in a hash map. The first time any index with
    value v is dequeued, enqueue ALL indices with value v, then delete that
    bucket. Any later visit to a value-v index would only reach nodes that
    are already visited (at an earlier or equal level), so re-scanning the
    bucket is pure waste. Each bucket is therefore scanned once, making the
    total work O(n).

Complexity:
    Time:  O(n) — each index enqueued once, each value bucket scanned once.
    Space: O(n) for the value->indices map, visited array and queue.

Alternative (Bidirectional BFS):
    Expand alternately from index 0 and index n-1, always growing the smaller
    frontier, and stop when they meet. Same O(n) bound with the bucket trick
    but usually explores far fewer nodes in practice.
"""
from collections import defaultdict, deque
from typing import List


class Solution:
    def minJumps(self, arr: List[int]) -> int:
        n = len(arr)
        if n == 1:
            return 0

        buckets = defaultdict(list)
        for i, v in enumerate(arr):
            buckets[v].append(i)

        visited = [False] * n
        visited[0] = True
        q = deque([0])
        steps = 0
        while q:
            for _ in range(len(q)):
                i = q.popleft()
                if i == n - 1:
                    return steps
                nxt = buckets.pop(arr[i], [])
                nxt.extend((i - 1, i + 1))
                for j in nxt:
                    if 0 <= j < n and not visited[j]:
                        visited[j] = True
                        q.append(j)
            steps += 1
        return -1  # unreachable for valid input

    def minJumpsBidirectional(self, arr: List[int]) -> int:
        n = len(arr)
        if n == 1:
            return 0

        buckets = defaultdict(list)
        for i, v in enumerate(arr):
            buckets[v].append(i)

        front, back = {0}, {n - 1}
        visited = {0, n - 1}
        steps = 0
        while front:
            if len(front) > len(back):
                front, back = back, front
            new_front = set()
            for i in front:
                for j in buckets.pop(arr[i], []) + [i - 1, i + 1]:
                    if j in back:
                        return steps + 1
                    if 0 <= j < n and j not in visited:
                        visited.add(j)
                        new_front.add(j)
            front = new_front
            steps += 1
        return -1


if __name__ == "__main__":
    s = Solution()
    cases = [
        ([100, -23, -23, 404, 100, 23, 23, 23, 3, 404], 3),
        ([7], 0),
        ([7, 6, 9, 6, 9, 6, 9, 7], 1),
        ([1, 2], 1),
        ([1, 2, 3, 4, 5], 4),                 # no equal values, walk right
        ([6, 1, 9], 2),
        ([11, 22, 7, 7, 7, 7, 7, 7, 7, 22, 13], 3),
        ([7] * 50000, 1),                     # clique — must not TLE
        (list(range(50000)), 49999),          # long chain
    ]
    for arr, expected in cases:
        assert s.minJumps(list(arr)) == expected, arr[:12]
        assert s.minJumpsBidirectional(list(arr)) == expected, arr[:12]
    print("All tests passed for 1345. Jump Game IV")

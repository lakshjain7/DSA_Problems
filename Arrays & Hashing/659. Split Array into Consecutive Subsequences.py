"""
659. Split Array into Consecutive Subsequences
Difficulty: Medium
Topics: Array, Hash Table, Greedy, Heap (Priority Queue)

Problem:
You are given an integer array nums that is sorted in non-decreasing order.

Determine if it is possible to split nums into one or more subsequences such
that both of the following conditions are true:
    - Each subsequence is a consecutive increasing sequence (i.e. each integer
      is exactly one more than the previous integer).
    - All subsequences have a length of 3 or more.

Return true if you can split nums according to the above conditions, or false
otherwise.

A subsequence of an array is a new array that is formed from the original
array by deleting some (can be none) of the elements without disturbing the
relative positions of the remaining elements.

Example 1:
    Input: nums = [1,2,3,3,4,5]
    Output: true
    Explanation: [1,2,3] and [3,4,5]

Example 2:
    Input: nums = [1,2,3,3,4,4,5,5]
    Output: true
    Explanation: [1,2,3,4,5] and [3,4,5]

Example 3:
    Input: nums = [1,2,3,4,4,5]
    Output: false
    Explanation: It is impossible to split nums into consecutive increasing
    subsequences of length 3 or more.

Constraints:
    1 <= nums.length <= 10^4
    -1000 <= nums[i] <= 1000
    nums is sorted in non-decreasing order.

Approach (Greedy with two hash maps):
    freq[x]  = how many copies of x are still unassigned.
    ends[x]  = how many already-built subsequences (length >= 3) end at x,
               i.e. are waiting for x + 1.
    Scan nums left to right; for each x still available:
      1. If some subsequence ends at x - 1, append x to it
         (ends[x-1] -= 1, ends[x] += 1). Extending is always at least as good
         as starting a new chain: a new chain would need x+1 and x+2, while
         extending needs nothing else, and any chain we could start later
         can still be started with the same future elements.
      2. Otherwise start a new chain x, x+1, x+2 — this requires both x+1 and
         x+2 to be available; consume them and record ends[x+2] += 1.
      3. If neither is possible, x cannot be placed → return False.

Complexity:
    Time:  O(n) — each element is processed a constant number of times.
    Space: O(n) — for the two hash maps.

Alternative (Min-heap per ending value):
    For each value v keep a min-heap of lengths of chains ending at v. When x
    arrives, pop the shortest chain ending at x-1 (if any) and push length+1
    to heap[x]; otherwise push 1. At the end every chain must have length >= 3.
    Extending the shortest chain is the greedy choice. O(n log n) time.
"""
from collections import Counter, defaultdict
import heapq


def is_possible(nums: list[int]) -> bool:
    freq = Counter(nums)
    ends: defaultdict[int, int] = defaultdict(int)
    for x in nums:
        if freq[x] == 0:
            continue
        freq[x] -= 1
        if ends[x - 1] > 0:
            ends[x - 1] -= 1
            ends[x] += 1
        elif freq[x + 1] > 0 and freq[x + 2] > 0:
            freq[x + 1] -= 1
            freq[x + 2] -= 1
            ends[x + 2] += 1
        else:
            return False
    return True


def is_possible_heap(nums: list[int]) -> bool:
    chains: defaultdict[int, list[int]] = defaultdict(list)  # end value -> heap of lengths
    for x in nums:
        if chains[x - 1]:
            length = heapq.heappop(chains[x - 1])
            heapq.heappush(chains[x], length + 1)
        else:
            heapq.heappush(chains[x], 1)
    return all(length >= 3 for heap in chains.values() for length in heap)


if __name__ == "__main__":
    for fn in (is_possible, is_possible_heap):
        assert fn([1, 2, 3, 3, 4, 5]) is True
        assert fn([1, 2, 3, 3, 4, 4, 5, 5]) is True
        assert fn([1, 2, 3, 4, 4, 5]) is False
        assert fn([1]) is False
        assert fn([1, 2]) is False
        assert fn([1, 2, 3]) is True
        assert fn([1, 1, 2, 2, 3, 3]) is True
        assert fn([1, 2, 4, 5, 6]) is False      # gap breaks first chain
        assert fn([-3, -2, -1, 0]) is True        # negatives
        assert fn([1, 2, 3, 4, 5, 5, 6, 7]) is True
        assert fn([4, 5, 6, 7, 7, 8, 8, 9, 10, 11]) is True
    print("All tests passed!")

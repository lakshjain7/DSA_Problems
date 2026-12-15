"""
352. Data Stream as Disjoint Intervals
Difficulty: Hard
Topics: Binary Search, Design, Ordered Set, Union Find

Problem:
Given a data stream input of non-negative integers a1, a2, ..., an,
summarize the numbers seen so far as a list of disjoint intervals.

Implement the SummaryRanges class:
    - SummaryRanges() Initializes the object with an empty stream.
    - void addNum(int value) Adds the integer value to the stream.
    - int[][] getIntervals() Returns a summary of the integers in the stream
      currently as a list of disjoint intervals [start_i, end_i]. The answer
      should be sorted by start_i.

Example 1:
    Input
    ["SummaryRanges", "addNum", "getIntervals", "addNum", "getIntervals",
     "addNum", "getIntervals", "addNum", "getIntervals", "addNum",
     "getIntervals"]
    [[], [1], [], [3], [], [7], [], [2], [], [6], []]
    Output
    [null, null, [[1, 1]], null, [[1, 1], [3, 3]], null,
     [[1, 1], [3, 3], [7, 7]], null, [[1, 3], [7, 7]], null,
     [[1, 3], [6, 7]]]

Constraints:
    - 0 <= value <= 10^4
    - At most 3 * 10^4 calls will be made to addNum and getIntervals.
    - At most 10^2 calls will be made to getIntervals.

Follow up: What if there are lots of merges and the number of disjoint
intervals is small compared to the size of the data stream?

Approach (sorted interval starts + binary search, merge on insert):
    Maintain `starts` (sorted list of interval starts) and `end_of[start]`.
    On addNum(v):
      1. Binary-search the rightmost interval with start <= v (index i).
         If it exists and v <= its end, v is already covered -> return.
      2. Check the two possible neighbours:
           left  touches if end_of[starts[i]] == v - 1
           right touches if starts[i+1] == v + 1
      3. Four cases:
           both  -> left.end = right.end, delete right
           left  -> left.end = v
           right -> replace right start with v (same position keeps order)
           none  -> insert [v, v] at position i+1
    Intervals stay disjoint and non-adjacent, so getIntervals is a simple
    walk. This directly answers the follow-up: work scales with the number
    of intervals k, not with the number of values seen.

    Why it works: invariant "intervals are sorted, disjoint and separated
    by at least one missing integer". A new value can only affect the
    interval immediately before it and immediately after it, which are
    exactly the binary-search neighbours.

Complexity (k = current number of intervals):
    addNum:       O(log k) search + O(k) list insert/delete (memmove; a
                  balanced BST / SortedList would make this O(log k)).
    getIntervals: O(k).
    Space:        O(k).

Alternative (Union-Find over values):
    Treat each value as a node; when adding v, union with v-1 and v+1 if
    present, tracking each component's min/max. getIntervals sorts the
    component roots: addNum ~O(alpha(n)), getIntervals O(k log k).
"""

from bisect import bisect_right
from typing import Dict, List


class SummaryRanges:
    def __init__(self) -> None:
        self.starts: List[int] = []
        self.end_of: Dict[int, int] = {}

    def addNum(self, value: int) -> None:
        starts, end_of = self.starts, self.end_of
        i = bisect_right(starts, value) - 1   # rightmost start <= value

        if i >= 0 and end_of[starts[i]] >= value:
            return  # already covered

        joins_left = i >= 0 and end_of[starts[i]] == value - 1
        joins_right = i + 1 < len(starts) and starts[i + 1] == value + 1

        if joins_left and joins_right:
            right_start = starts.pop(i + 1)
            end_of[starts[i]] = end_of.pop(right_start)
        elif joins_left:
            end_of[starts[i]] = value
        elif joins_right:
            right_start = starts[i + 1]
            end_of[value] = end_of.pop(right_start)
            starts[i + 1] = value
        else:
            starts.insert(i + 1, value)
            end_of[value] = value

    def getIntervals(self) -> List[List[int]]:
        return [[s, self.end_of[s]] for s in self.starts]


class SummaryRangesUF:
    """Union-Find alternative: components carry their min and max."""

    def __init__(self) -> None:
        self.parent: Dict[int, int] = {}
        self.lo: Dict[int, int] = {}
        self.hi: Dict[int, int] = {}

    def _find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:          # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def _union(self, a: int, b: int) -> None:
        ra, rb = self._find(a), self._find(b)
        if ra == rb:
            return
        self.parent[rb] = ra
        self.lo[ra] = min(self.lo[ra], self.lo.pop(rb))
        self.hi[ra] = max(self.hi[ra], self.hi.pop(rb))

    def addNum(self, value: int) -> None:
        if value in self.parent:
            return
        self.parent[value] = value
        self.lo[value] = self.hi[value] = value
        if value - 1 in self.parent:
            self._union(value - 1, value)
        if value + 1 in self.parent:
            self._union(value, value + 1)

    def getIntervals(self) -> List[List[int]]:
        return sorted([self.lo[r], self.hi[r]] for r in self.lo)


def brute_intervals(values: List[int]) -> List[List[int]]:
    res: List[List[int]] = []
    for v in sorted(set(values)):
        if res and res[-1][1] == v - 1:
            res[-1][1] = v
        else:
            res.append([v, v])
    return res


if __name__ == "__main__":
    import random

    for cls in (SummaryRanges, SummaryRangesUF):
        sr = cls()
        sr.addNum(1)
        assert sr.getIntervals() == [[1, 1]]
        sr.addNum(3)
        assert sr.getIntervals() == [[1, 1], [3, 3]]
        sr.addNum(7)
        assert sr.getIntervals() == [[1, 1], [3, 3], [7, 7]]
        sr.addNum(2)
        assert sr.getIntervals() == [[1, 3], [7, 7]]
        sr.addNum(6)
        assert sr.getIntervals() == [[1, 3], [6, 7]]

        # Edge cases
        sr = cls()
        assert sr.getIntervals() == []          # empty stream
        sr.addNum(0)
        sr.addNum(0)                            # duplicate
        assert sr.getIntervals() == [[0, 0]]
        sr.addNum(10000)
        assert sr.getIntervals() == [[0, 0], [10000, 10000]]
        sr.addNum(2)
        sr.addNum(1)                            # bridges both sides
        assert sr.getIntervals() == [[0, 2], [10000, 10000]]
        sr.addNum(9999)                         # extends right interval left
        assert sr.getIntervals() == [[0, 2], [9999, 10000]]

        # Randomised check against brute force
        rng = random.Random(352)
        for _ in range(200):
            sr = cls()
            seen: List[int] = []
            for _ in range(rng.randint(1, 60)):
                v = rng.randint(0, 40)
                sr.addNum(v)
                seen.append(v)
                assert sr.getIntervals() == brute_intervals(seen), (cls, seen)

    print("All tests passed!")

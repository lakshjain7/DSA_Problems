"""
1105. Filling Bookcase Shelves
Difficulty: Medium
Topics: Array, Dynamic Programming

Problem:
You are given an array `books` where books[i] = [thickness_i, height_i]
indicates the thickness and height of the ith book. You are also given an
integer `shelfWidth`.

We want to place these books in order onto bookcase shelves that have a total
width shelfWidth. We choose some of the books to place on this shelf such that
the sum of their thickness is less than or equal to shelfWidth, then build
another level of the shelf of the bookcase so that the total height of the
bookcase has increased by the maximum height of the books we just put down.
We repeat this process until there are no more books to place.

Note that at each step of the above process, the order of the books we place
is the same order as the given sequence of books.

Return the minimum possible height that the total bookshelf can be after
placing shelves in this manner.

Example 1:
    Input: books = [[1,1],[2,3],[2,3],[1,1],[1,1],[1,1],[1,2]], shelfWidth = 4
    Output: 6
    Explanation: The sum of the heights of the 3 shelves is 1 + 3 + 2 = 6.
    Notice that book number 2 does not have to be on the first shelf.

Example 2:
    Input: books = [[1,3],[2,4],[3,2]], shelfWidth = 6
    Output: 4

Constraints:
    1 <= books.length <= 1000
    1 <= thickness_i <= shelfWidth <= 1000
    1 <= height_i <= 1000

Approach (1-D DP over prefixes / "partition into contiguous groups"):
    Because order is fixed, a placement is just a split of the array into
    contiguous segments, each of total thickness <= shelfWidth; its cost is
    the sum of each segment's max height.
    dp[i] = min height to shelve the first i books. dp[0] = 0.
    For each i, the last shelf holds books j..i-1 for some j. Walk j from i-1
    down to 0, accumulating width and the running max height, and stop once
    width exceeds shelfWidth:
        dp[i] = min(dp[j] + max(h[j..i-1]))
    This is optimal because every valid layout ends with some last shelf, and
    the books before it are an independent, smaller instance of the problem.

Complexity:
    Time:  O(n * k) where k <= min(n, shelfWidth) books fit on one shelf;
           O(n^2) worst case.
    Space: O(n) for the dp array.

Alternative (top-down memoised recursion):
    solve(i, remaining_width, cur_max): either put book i on the current
    shelf (if it fits) or start a new shelf. Correct but the state space is
    O(n * W * H) in theory; the bottom-up prefix DP above is cleaner. A
    memoised "start a new shelf at index i" recursion is shown below and is
    equivalent to the tabulation.
"""
from functools import lru_cache
from typing import List


class Solution:
    def minHeightShelves(self, books: List[List[int]], shelfWidth: int) -> int:
        n = len(books)
        dp = [0] + [float("inf")] * n
        for i in range(1, n + 1):
            width = 0
            height = 0
            for j in range(i - 1, -1, -1):
                width += books[j][0]
                if width > shelfWidth:
                    break
                height = max(height, books[j][1])
                dp[i] = min(dp[i], dp[j] + height)
        return dp[n]

    def minHeightShelvesMemo(self, books: List[List[int]], shelfWidth: int) -> int:
        n = len(books)

        @lru_cache(maxsize=None)
        def solve(i: int) -> int:
            # min height to place books[i:] starting on a fresh shelf
            if i == n:
                return 0
            best = float("inf")
            width = height = 0
            for j in range(i, n):
                width += books[j][0]
                if width > shelfWidth:
                    break
                height = max(height, books[j][1])
                best = min(best, height + solve(j + 1))
            return best

        return solve(0)


if __name__ == "__main__":
    s = Solution()
    cases = [
        ([[1, 1], [2, 3], [2, 3], [1, 1], [1, 1], [1, 1], [1, 2]], 4, 6),
        ([[1, 3], [2, 4], [3, 2]], 6, 4),
        ([[5, 7]], 5, 7),                              # single book, exact fit
        ([[1, 1], [1, 1], [1, 1]], 1, 3),               # one book per shelf
        ([[1, 1], [1, 1], [1, 1]], 3, 1),               # all on one shelf
        ([[1, 10], [1, 1], [1, 1]], 2, 11),             # greedy fill gives 10+1=11
        ([[7, 3], [8, 7], [2, 7], [2, 5]], 10, 15),
    ]
    for books, w, expected in cases:
        assert s.minHeightShelves(books, w) == expected, (books, w)
        assert s.minHeightShelvesMemo(books, w) == expected, (books, w)
    print("All tests passed for 1105. Filling Bookcase Shelves")

"""
712. Minimum ASCII Delete Sum for Two Strings
Difficulty: Medium
Topics: String, Dynamic Programming

Problem:
Given two strings s1 and s2, return the lowest possible sum of the ASCII values
of deleted characters needed to make the two strings equal. Characters may be
deleted from either string.

Example 1:
    Input:  s1 = "sea", s2 = "eat"
    Output: 231
    Explanation: Delete "s" (115) from "sea" and "t" (116) from "eat".
    Both strings become "ea", and 115 + 116 = 231.

Example 2:
    Input:  s1 = "delete", s2 = "leet"
    Output: 403
    Explanation: Delete "dee" from "delete" to get "let" (100 + 101 + 101) and
    one "e" from "leet" to get "let" (101). The total is 403.

Constraints:
    - 1 <= s1.length, s2.length <= 1000
    - s1 and s2 consist of lowercase English letters

Approach (bottom-up DP with one row):
    Let dp[i][j] be the minimum delete sum that makes s1[:i] equal to s2[:j].
    - Base cases: dp[0][j] is the ASCII sum of s2[:j], and dp[i][0] is the ASCII
      sum of s1[:i], since every character has to go.
    - If s1[i-1] == s2[j-1], keep both: dp[i][j] = dp[i-1][j-1].
    - Otherwise at least one of the two last characters is deleted:
      dp[i][j] = min(dp[i-1][j] + ord(s1[i-1]), dp[i][j-1] + ord(s2[j-1])).
    Keeping a matching pair is always safe: any solution that deletes one of
    them can be changed to keep the pair without costing more.
    Each row depends only on the previous one, so a single array plus the saved
    diagonal value is enough.

    Time:  O(m * n)
    Space: O(n)

Alternative (heaviest common subsequence):
    The kept characters form a common subsequence. Minimising the deleted sum is
    the same as maximising the kept sum, so find the common subsequence with the
    largest ASCII sum W and return sum(s1) + sum(s2) - 2 * W.

    Time:  O(m * n)
    Space: O(m * n)
"""


def minimum_delete_sum(s1: str, s2: str) -> int:
    """Bottom-up DP using a single row."""
    dp = [0] * (len(s2) + 1)
    for j, ch in enumerate(s2, 1):
        dp[j] = dp[j - 1] + ord(ch)

    for a in s1:
        diagonal = dp[0]  # dp[i-1][j-1]
        dp[0] += ord(a)
        for j, b in enumerate(s2, 1):
            above = dp[j]  # dp[i-1][j]
            if a == b:
                dp[j] = diagonal
            else:
                dp[j] = min(above + ord(a), dp[j - 1] + ord(b))
            diagonal = above

    return dp[-1]


def minimum_delete_sum_lcs(s1: str, s2: str) -> int:
    """Subtract the heaviest common subsequence from the total."""
    m, n = len(s1), len(s2)
    best = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                best[i][j] = best[i - 1][j - 1] + ord(s1[i - 1])
            else:
                best[i][j] = max(best[i - 1][j], best[i][j - 1])

    total = sum(map(ord, s1)) + sum(map(ord, s2))
    return total - 2 * best[m][n]


if __name__ == "__main__":
    cases = [
        ("sea", "eat", 231),
        ("delete", "leet", 403),
        ("a", "a", 0),                      # already equal
        ("a", "b", 97 + 98),                # nothing in common
        ("abc", "abc", 0),
        ("abc", "b", 97 + 99),              # s2 is a subsequence of s1
        ("ab", "ba", 97 + 97),              # keep the heavier "b"
        ("aaaa", "aa", 2 * 97),             # repeated characters
        ("az", "za", 97 + 97),              # keep "z", delete both "a"s
        ("a" * 1000, "b" * 1000, 195000),   # maximum size
    ]
    for solve in (minimum_delete_sum, minimum_delete_sum_lcs):
        for s1, s2, expected in cases:
            assert solve(s1, s2) == expected
            assert solve(s2, s1) == expected  # the problem is symmetric

    print("All tests passed!")

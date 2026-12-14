"""
1092. Shortest Common Supersequence
Difficulty: Hard
Topics: String, Dynamic Programming (LCS reconstruction)

Problem
-------
Given two strings str1 and str2, return the shortest string that has both
str1 and str2 as subsequences. If there are multiple valid strings, return
any of them.

A string s is a subsequence of string t if deleting some number of
characters from t (possibly 0) results in the string s.

Example 1:
    Input: str1 = "abac", str2 = "cab"
    Output: "cabac"
    Explanation:
        str1 = "abac" is a subsequence of "cabac" (delete the first "c").
        str2 = "cab"  is a subsequence of "cabac" (delete the last "ac").
        This is the shortest string satisfying both.

Example 2:
    Input: str1 = "aaaaaaaa", str2 = "aaaaaaaa"
    Output: "aaaaaaaa"

Constraints:
    1 <= str1.length, str2.length <= 1000
    str1 and str2 consist of lowercase English letters.

Approach — LCS table, then walk it backwards
-------------------------------------------
Every character of a common supersequence comes from str1, from str2, or
from both at once. Characters shared "at once" must form a common
subsequence, so the shortest supersequence has length

        |str1| + |str2| - LCS(str1, str2)

and is obtained by merging the two strings around one longest common
subsequence, emitting each LCS character only once.

1. Build dp[i][j] = LCS length of str1[i:] and str2[j:] (suffix form, so the
   reconstruction can walk forwards and append naturally).
2. Walk from (0, 0):
     - str1[i] == str2[j]: this char belongs to the LCS -> emit once, i++, j++.
     - else move in the direction that keeps the larger LCS:
         dp[i+1][j] >= dp[i][j+1] -> emit str1[i], i++
         otherwise                -> emit str2[j], j++
3. When one string runs out, append the rest of the other.

Every emitted char is consumed from at least one string, and LCS chars from
both, so the result contains both strings as subsequences with exactly
|str1| + |str2| - LCS characters.

Complexity
----------
Time:  O(n * m) to fill the table, O(n + m) to reconstruct.
Space: O(n * m) for the table (needed for reconstruction).
"""

from typing import List


def shortest_common_supersequence(str1: str, str2: str) -> str:
    n, m = len(str1), len(str2)
    dp: List[List[int]] = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if str1[i] == str2[j]:
                dp[i][j] = dp[i + 1][j + 1] + 1
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])

    out: List[str] = []
    i = j = 0
    while i < n and j < m:
        if str1[i] == str2[j]:
            out.append(str1[i])
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            out.append(str1[i])
            i += 1
        else:
            out.append(str2[j])
            j += 1
    out.append(str1[i:])
    out.append(str2[j:])
    return "".join(out)


# ---------------------------------------------------------------------------
# Alternative — direct SCS-length DP, then reconstruct
# ---------------------------------------------------------------------------
# scs[i][j] = length of the shortest common supersequence of str1[:i] and
# str2[:j]:
#     scs[i][0] = i, scs[0][j] = j
#     scs[i][j] = scs[i-1][j-1] + 1                 if str1[i-1] == str2[j-1]
#               = min(scs[i-1][j], scs[i][j-1]) + 1  otherwise
# Reconstruct from (n, m) backwards and reverse. Same complexity; this form
# reasons about the supersequence directly instead of via the LCS.
def shortest_common_supersequence_direct(str1: str, str2: str) -> str:
    n, m = len(str1), len(str2)
    scs = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        scs[i][0] = i
    for j in range(m + 1):
        scs[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if str1[i - 1] == str2[j - 1]:
                scs[i][j] = scs[i - 1][j - 1] + 1
            else:
                scs[i][j] = min(scs[i - 1][j], scs[i][j - 1]) + 1

    out: List[str] = []
    i, j = n, m
    while i > 0 and j > 0:
        if str1[i - 1] == str2[j - 1]:
            out.append(str1[i - 1])
            i -= 1
            j -= 1
        elif scs[i - 1][j] <= scs[i][j - 1]:
            out.append(str1[i - 1])
            i -= 1
        else:
            out.append(str2[j - 1])
            j -= 1
    while i > 0:
        out.append(str1[i - 1])
        i -= 1
    while j > 0:
        out.append(str2[j - 1])
        j -= 1
    return "".join(reversed(out))


def _is_subseq(s: str, t: str) -> bool:
    it = iter(t)
    return all(c in it for c in s)


def _lcs(a: str, b: str) -> int:
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b):
            cur.append(prev[j] + 1 if ca == cb else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def _check(f, a: str, b: str) -> None:
    res = f(a, b)
    assert _is_subseq(a, res), (a, b, res)
    assert _is_subseq(b, res), (a, b, res)
    assert len(res) == len(a) + len(b) - _lcs(a, b), (a, b, res)


if __name__ == "__main__":
    for f in (shortest_common_supersequence, shortest_common_supersequence_direct):
        # Example 1: any valid answer of length 5 is accepted
        r = f("abac", "cab")
        assert len(r) == 5 and _is_subseq("abac", r) and _is_subseq("cab", r)
        assert f("aaaaaaaa", "aaaaaaaa") == "aaaaaaaa"
        # disjoint alphabets -> concatenation length
        assert len(f("abc", "xyz")) == 6
        # one string is a subsequence of the other
        assert f("ace", "abcde") == "abcde"
        assert f("a", "a") == "a"
        for a, b in [("abac", "cab"), ("geek", "eke"), ("AGGTAB", "GXTXAYB"),
                     ("bbbaaaba", "bbababbb"), ("a", "b"), ("abcd", "dcba")]:
            _check(f, a, b)

    import random
    random.seed(1092)
    for _ in range(500):
        a = "".join(random.choice("abc") for _ in range(random.randint(1, 9)))
        b = "".join(random.choice("abc") for _ in range(random.randint(1, 9)))
        _check(shortest_common_supersequence, a, b)
        _check(shortest_common_supersequence_direct, a, b)

    # worst-case size runs comfortably
    big1 = "".join(random.choice("ab") for _ in range(1000))
    big2 = "".join(random.choice("ab") for _ in range(1000))
    _check(shortest_common_supersequence, big1, big2)

    print("All tests passed for 1092. Shortest Common Supersequence")

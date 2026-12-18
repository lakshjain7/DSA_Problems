"""
1239. Maximum Length of a Concatenated String with Unique Characters
Difficulty: Medium
Topics: Array, String, Backtracking, Bit Manipulation

Problem
-------
You are given an array of strings arr. A string s is formed by the
concatenation of a subsequence of arr that has unique characters.

Return the maximum possible length of s.

A subsequence is an array that can be derived from another array by deleting
some or no elements without changing the order of the remaining elements.

Example 1:
    Input: arr = ["un","iq","ue"]
    Output: 4
    Explanation: All the valid concatenations are "", "un", "iq", "ue",
    "uniq" ("un" + "iq") and "ique" ("iq" + "ue"). Maximum length is 4.

Example 2:
    Input: arr = ["cha","r","act","ers"]
    Output: 6
    Explanation: Possible longest valid concatenations are "chaers"
    ("cha" + "ers") and "acters" ("act" + "ers").

Example 3:
    Input: arr = ["abcdefghijklmnopqrstuvwxyz"]
    Output: 26

Constraints:
    1 <= arr.length <= 16
    1 <= arr[i].length <= 26
    arr[i] contains only lowercase English letters.

Approach (backtracking over 26-bit masks)
-----------------------------------------
1. Convert each word into a 26-bit mask. A word that repeats a letter by
   itself can never be used, so drop it.
2. DFS over the words in order, carrying the mask of letters used so far.
   At index i we either skip word i or take it, but only if
   (used & mask[i]) == 0, i.e. no shared letters.
3. The answer is the largest popcount of any mask reached.

Why it works: every valid concatenation corresponds to exactly one
include/exclude path, and the bitmask check is exactly the "all characters
unique" condition. Pruning on conflicts cuts the 2^n tree substantially.

Complexity
----------
Time:  O(2^n) in the worst case (n <= 16), each step O(1) via bit ops.
Space: O(n) recursion depth (plus O(n) for the masks).

Alternative (iterative set-of-masks DP)
---------------------------------------
Keep a list of all reachable unique masks, starting with [0]. For each word
mask m, extend the list with (x | m) for every x that doesn't overlap m.
Same O(2^n) bound, no recursion.
"""
from typing import List


def max_length(arr: List[str]) -> int:
    masks: List[int] = []
    for w in arr:
        m = 0
        for ch in w:
            bit = 1 << (ord(ch) - 97)
            if m & bit:
                m = -1
                break
            m |= bit
        if m != -1:
            masks.append(m)

    best = 0

    def dfs(i: int, used: int) -> None:
        nonlocal best
        best = max(best, used.bit_count() if hasattr(used, "bit_count") else bin(used).count("1"))
        for j in range(i, len(masks)):
            if used & masks[j] == 0:
                dfs(j + 1, used | masks[j])

    dfs(0, 0)
    return best


def max_length_iterative(arr: List[str]) -> int:
    reachable = [0]
    best = 0
    for w in arr:
        m = 0
        ok = True
        for ch in w:
            bit = 1 << (ord(ch) - 97)
            if m & bit:
                ok = False
                break
            m |= bit
        if not ok:
            continue
        for x in reachable[:]:
            if x & m == 0:
                nm = x | m
                reachable.append(nm)
                best = max(best, bin(nm).count("1"))
    return best


if __name__ == "__main__":
    for f in (max_length, max_length_iterative):
        assert f(["un", "iq", "ue"]) == 4
        assert f(["cha", "r", "act", "ers"]) == 6
        assert f(["abcdefghijklmnopqrstuvwxyz"]) == 26
        assert f(["aa", "bb"]) == 0                 # every word self-conflicts
        assert f(["a"]) == 1
        assert f(["ab", "cd", "ab"]) == 4
        assert f(["aa", "abc", "d"]) == 4           # skip invalid "aa"
        assert f(["abc", "def", "ghi", "adg"]) == 9
    print("All tests passed for 1239. Maximum Length of a Concatenated String with Unique Characters")

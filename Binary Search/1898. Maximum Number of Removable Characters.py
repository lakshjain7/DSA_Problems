"""
1898. Maximum Number of Removable Characters
Difficulty: Medium
Topics: Array, Two Pointers, String, Binary Search

Problem:
You are given two strings s and p where p is a subsequence of s. You are also
given a distinct 0-indexed integer array removable containing a subset of
indices of s (s is also 0-indexed).

You want to choose an integer k (0 <= k <= removable.length) such that, after
removing k characters from s using the first k indices in removable, p is
still a subsequence of s. More formally, you will mark the character at
s[removable[i]] for each 0 <= i < k, then remove all marked characters and
check if p is still a subsequence.

Return the maximum k you can choose such that p is still a subsequence of s
after the removals.

A subsequence of a string is a new string generated from the original string
with some characters (can be none) deleted without changing the relative order
of the remaining characters.

Example 1:
    Input: s = "abcacb", p = "ab", removable = [3,1,0]
    Output: 2
    Explanation: After removing indices 3 and 1, "abcacb" becomes "accb".
    "ab" is a subsequence of "accb". Removing index 0 as well gives "ccb",
    and "ab" is no longer a subsequence.

Example 2:
    Input: s = "abcbddddd", p = "abcd", removable = [3,2,1,4,5,6]
    Output: 1

Example 3:
    Input: s = "abcab", p = "abc", removable = [0,1,2,3,4]
    Output: 0

Constraints:
    1 <= p.length <= s.length <= 10^5
    0 <= removable.length < s.length
    0 <= removable[i] < s.length
    p is a subsequence of s.
    s and p both consist of lowercase English letters.
    The elements in removable are distinct.

Approach (Binary Search on the Answer):
    The predicate "p is still a subsequence after removing the first k
    indices" is MONOTONIC: if it holds for k, it holds for every k' < k
    (removing fewer characters can only keep more of s). So the valid k's
    form a prefix [0 .. K], and we binary search for the largest K.

    To test a candidate k in O(n) without rebuilding strings, record for each
    index of s the step at which it gets removed:
        removed_at[removable[i]] = i
    Index j is "removed" for candidate k iff removed_at[j] < k. Then run the
    standard two-pointer subsequence check, skipping removed indices.

Complexity:
    Time:  O((n + r) log r) where n = len(s), r = len(removable).
           Each check is O(n + m); we do O(log r) checks.
    Space: O(n) for the removed_at array.

Alternative:
    Linear scan of k from 0 upward, rechecking each time — O(r * n), too slow
    for 10^5 but useful as a brute-force reference in tests.
"""

from typing import List


def maximum_removals(s: str, p: str, removable: List[int]) -> int:
    n = len(s)
    INF = len(removable)  # never removed
    removed_at = [INF] * n
    for step, idx in enumerate(removable):
        removed_at[idx] = step

    def still_subsequence(k: int) -> bool:
        j = 0
        for i in range(n):
            if removed_at[i] < k:
                continue
            if s[i] == p[j]:
                j += 1
                if j == len(p):
                    return True
        return False

    lo, hi = 0, len(removable)  # answer lies in [lo, hi]
    while lo < hi:
        mid = (lo + hi + 1) // 2  # upper mid so lo always moves
        if still_subsequence(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def maximum_removals_bruteforce(s: str, p: str, removable: List[int]) -> int:
    """Alternative: try k = 0, 1, 2, ... rebuilding s each time. O(r * n)."""
    def is_subseq(t: str) -> bool:
        it = iter(t)
        return all(c in it for c in p)

    best = 0
    for k in range(len(removable) + 1):
        gone = set(removable[:k])
        t = "".join(c for i, c in enumerate(s) if i not in gone)
        if is_subseq(t):
            best = k
        else:
            break
    return best


if __name__ == "__main__":
    # Examples
    assert maximum_removals("abcacb", "ab", [3, 1, 0]) == 2
    assert maximum_removals("abcbddddd", "abcd", [3, 2, 1, 4, 5, 6]) == 1
    assert maximum_removals("abcab", "abc", [0, 1, 2, 3, 4]) == 0

    # Edge: empty removable
    assert maximum_removals("abc", "abc", []) == 0
    # Edge: can remove everything listed
    assert maximum_removals("aaaa", "a", [0, 1, 2]) == 3
    # Edge: p == s, nothing removable without breaking
    assert maximum_removals("xyz", "xyz", [1, 0]) == 0
    # Edge: single char
    assert maximum_removals("ab", "b", [0]) == 1

    # Randomized cross-check against brute force
    import random
    random.seed(1898)
    for _ in range(300):
        n = random.randint(1, 12)
        s = "".join(random.choice("ab") for _ in range(n))
        # build p as a random subsequence of s
        p = "".join(c for c in s if random.random() < 0.4) or s[0]
        r = random.randint(0, n - 1)
        rem = random.sample(range(n), r)
        assert maximum_removals(s, p, rem) == maximum_removals_bruteforce(s, p, rem), (s, p, rem)

    print("All tests passed for 1898. Maximum Number of Removable Characters")

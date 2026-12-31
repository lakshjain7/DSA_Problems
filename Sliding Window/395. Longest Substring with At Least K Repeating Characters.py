"""
395. Longest Substring with At Least K Repeating Characters
Difficulty: Medium
Topics: Hash Table, String, Divide and Conquer, Sliding Window

Problem:
Given a string s and an integer k, return the length of the longest substring
of s such that the frequency of each character in this substring is greater
than or equal to k. If no such substring exists, return 0.

Example 1:
    Input: s = "aaabb", k = 3
    Output: 3
    Explanation: "aaa" is the longest, as 'a' is repeated 3 times.

Example 2:
    Input: s = "ababbc", k = 2
    Output: 5
    Explanation: "ababb" has 'a' twice and 'b' three times.

Constraints:
    1 <= s.length <= 10^4
    s consists of only lowercase English letters.
    1 <= k <= 10^5

Approach (sliding window, one pass per distinct-character count):
A plain window fails here because growing it can both fix and break validity,
so there is no clear rule for when to shrink. Fixing the number of distinct
characters allowed restores that rule. For each target = 1..(distinct in s):
  - expand right, tracking the distinct characters in the window and how many
    of them already appear at least k times;
  - shrink from the left while distinct > target;
  - if distinct == target and all of them reach k, record the window length.
The best substring has some number of distinct characters, d. In the pass with
target = d, the window ending at its right edge is the longest one with at most
d distinct characters, so it contains the best substring. It has the same d
characters with counts at least as large, so it is valid and gets recorded.

Complexity:
    Time:  O(26 * n), i.e. O(n); each pass moves both pointers at most n steps
    Space: O(26), i.e. O(1)

Alternative (divide and conquer):
A character occurring fewer than k times in s can never be in a valid
substring, so split on it and recurse into the pieces. Every level removes at
least one letter from the alphabet, so the depth is at most 26.
    Time: O(26 * n), Space: O(n) for the pieces
"""

from collections import Counter, defaultdict


def longest_substring(s: str, k: int) -> int:
    best = 0
    for target in range(1, len(set(s)) + 1):
        count: defaultdict[str, int] = defaultdict(int)
        left = distinct = at_least_k = 0
        for right, ch in enumerate(s):
            if count[ch] == 0:
                distinct += 1
            count[ch] += 1
            if count[ch] == k:
                at_least_k += 1

            while distinct > target:
                out = s[left]
                if count[out] == k:
                    at_least_k -= 1
                count[out] -= 1
                if count[out] == 0:
                    distinct -= 1
                left += 1

            if distinct == target == at_least_k:
                best = max(best, right - left + 1)
    return best


def longest_substring_divide(s: str, k: int) -> int:
    if len(s) < k:
        return 0
    for ch, freq in Counter(s).items():
        if freq < k:
            return max(longest_substring_divide(part, k) for part in s.split(ch))
    return len(s)


if __name__ == "__main__":
    import random

    cases = [
        ("aaabb", 3, 3),
        ("ababbc", 2, 5),
        ("a", 1, 1),
        ("a", 2, 0),
        ("abc", 1, 3),
        ("abcdef", 2, 0),
        ("aaaa", 4, 4),
        ("aaaa", 100000, 0),
        ("bbaaacbd", 3, 3),
        ("ababacb", 3, 0),
    ]
    for solve in (longest_substring, longest_substring_divide):
        for s, k, expected in cases:
            assert solve(s, k) == expected, (solve.__name__, s, k)

    # Cross-check both solutions against brute force on small random inputs.
    def brute(s: str, k: int) -> int:
        return max(
            (
                j - i
                for i in range(len(s))
                for j in range(i + 1, len(s) + 1)
                if min(Counter(s[i:j]).values()) >= k
            ),
            default=0,
        )

    rng = random.Random(395)
    for _ in range(300):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 14)))
        k = rng.randint(1, 4)
        expected = brute(s, k)
        assert longest_substring(s, k) == expected, (s, k)
        assert longest_substring_divide(s, k) == expected, (s, k)

    print("All tests passed!")

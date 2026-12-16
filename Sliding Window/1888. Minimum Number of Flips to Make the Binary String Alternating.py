"""
1888. Minimum Number of Flips to Make the Binary String Alternating
Difficulty: Medium
Topics: String, Sliding Window, Dynamic Programming

Problem:
You are given a binary string s. You are allowed to perform two types of
operations on the string in any sequence:

  Type-1: Remove the character at the start of the string s and append it to
          the end of the string.
  Type-2: Pick any character in s and flip its value, i.e., if its value is
          '0' it becomes '1' and vice-versa.

Return the minimum number of type-2 operations you need to perform such that
s becomes alternating.

The string is called alternating if no two adjacent characters are equal.
For example, the strings "010" and "1010" are alternating, while the string
"0100" is not.

Example 1:
    Input: s = "111000"
    Output: 2
    Explanation: Use the first operation two times to make s = "100011".
    Then, use the second operation on the third and sixth elements to make
    s = "101010".

Example 2:
    Input: s = "010"
    Output: 0
    Explanation: The string is already alternating.

Example 3:
    Input: s = "1110"
    Output: 1
    Explanation: Use the second operation on the second element to make
    s = "1010".

Constraints:
    1 <= s.length <= 10^5
    s[i] is either '0' or '1'.

Approach (sliding window over s + s):
Every sequence of type-1 operations produces a rotation of s, and every
rotation of s is a length-n window of t = s + s. So the question becomes:
over all length-n windows of t, what is the fewest mismatches against an
alternating target?

There are only two alternating targets: "0101..." and "1010...". Build both
for length 2n and slide a window of size n across t, keeping a running count
of mismatches against each target (diff1, diff2). When a character enters
the window, add its mismatch. When one leaves, subtract its mismatch. Every
full window gives a candidate min(diff1, diff2).

Why it works: the target patterns are aligned to absolute positions in t.
A window that starts at index i is compared against target[i:i+n], which is
still alternating, so it is a valid target for that rotation. Since there are
only two alternating strings of length n, comparing against both covers every
case.

Complexity:
    Time:  O(n), since each of the 2n characters enters and leaves the window once.
    Space: O(1) extra with parity arithmetic instead of building strings
           (the version below derives the targets from index parity).

Alternative:
Prefix/suffix counts. A rotation by k splits s into s[k:] + s[:k]. For each
part, precompute how many mismatches it has against each alternating pattern
by index parity, then combine. This is also O(n), but needs care with odd and
even lengths. The sliding window above handles both automatically.
"""


def min_flips(s: str) -> int:
    n = len(s)
    best = n
    diff1 = diff2 = 0  # mismatches vs "0101..." and vs "1010..."
    for i in range(2 * n):
        c = s[i % n]
        exp1 = '0' if i % 2 == 0 else '1'
        if c != exp1:
            diff1 += 1
        else:
            diff2 += 1
        left = i - n
        if left >= 0:
            lc = s[left % n]
            lexp1 = '0' if left % 2 == 0 else '1'
            if lc != lexp1:
                diff1 -= 1
            else:
                diff2 -= 1
        if i >= n - 1:
            best = min(best, diff1, diff2)
    return best


def min_flips_prefix(s: str) -> int:
    """Alternative: prefix/suffix mismatch counts with rotation split."""
    n = len(s)
    # pre[k] = mismatches of s[:k] vs pattern starting with '0' at index 0
    pre = [0] * (n + 1)
    for i, c in enumerate(s):
        pre[i + 1] = pre[i] + (c != ('0' if i % 2 == 0 else '1'))
    best = n
    for k in range(n):
        # rotated string r = s[k:] + s[:k]; char s[j] lands at index (j - k) mod n
        # suffix part s[k:]: index j -> j-k; parity flips relative to j iff k is odd
        suf_mis0 = pre[n] - pre[k]          # mismatches vs '0'-start by original index
        suf_len = n - k
        suf = suf_mis0 if k % 2 == 0 else suf_len - suf_mis0
        # prefix part s[:k]: index j -> j + (n-k); parity flips iff (n-k) is odd
        pre_mis0 = pre[k]
        pre_part = pre_mis0 if (n - k) % 2 == 0 else k - pre_mis0
        total0 = suf + pre_part
        best = min(best, total0, n - total0)
    return best


if __name__ == "__main__":
    import random

    cases = [
        ("111000", 2),
        ("010", 0),
        ("1110", 1),
        ("0", 0),
        ("1", 0),
        ("00", 1),
        ("01", 0),
        ("01001001101", 2),
        ("10", 0),
        ("000", 1),
    ]
    for s, exp in cases:
        assert min_flips(s) == exp, (s, min_flips(s), exp)
        assert min_flips_prefix(s) == exp, (s, min_flips_prefix(s), exp)

    def brute(s: str) -> int:
        n = len(s)
        best = n
        for k in range(n):
            r = s[k:] + s[:k]
            m = sum(c != ('0' if i % 2 == 0 else '1') for i, c in enumerate(r))
            best = min(best, m, n - m)
        return best

    for _ in range(500):
        s = ''.join(random.choice('01') for _ in range(random.randint(1, 12)))
        assert min_flips(s) == brute(s) == min_flips_prefix(s), s

    print("All tests passed for 1888.")

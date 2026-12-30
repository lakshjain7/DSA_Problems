"""
443. String Compression
Difficulty: Medium
Topics: Two Pointers, String

Problem
-------
Given an array of characters `chars`, compress it as follows. For each group of
consecutive repeating characters, write the character, followed by the group's
length if that length is greater than 1. Lengths of 10 or more are split into
separate digit characters.

Store the result in the input array itself and return its new length. The
algorithm must use only constant extra space. Whatever remains in the array
beyond the returned length does not matter.

Example 1:
    Input:  ["a","a","b","b","c","c","c"]
    Output: 6, with chars starting ["a","2","b","2","c","3"]

Example 2:
    Input:  ["a"]
    Output: 1, with chars starting ["a"]

Example 3:
    Input:  ["a","b","b","b","b","b","b","b","b","b","b","b","b"]
    Output: 4, with chars starting ["a","b","1","2"]

Constraints:
    1 <= chars.length <= 2000
    chars[i] is a lowercase or uppercase English letter, a digit or a symbol

Approach: read and write pointers
---------------------------------
`read` scans the array one group at a time while `write` marks where the next
output character goes.

Overwriting in place is safe because `write` never passes `read`: a group of
length 1 produces 1 character, and a group of length k >= 2 produces
1 + digits(k) <= k characters. The output for the groups handled so far
therefore always fits in the space those groups occupied.

Complexity
----------
    Time:  O(n) - each character is read once and written at most once.
    Space: O(1) - the count has at most 4 digits, since n <= 2000.

Alternative: itertools.groupby
------------------------------
Build the compressed output with groupby, then copy it back. It is shorter, but
it uses O(n) extra space and so breaks the constant-space requirement.
"""

from itertools import groupby
from typing import List


def compress(chars: List[str]) -> int:
    """Two pointers, in place, O(1) extra space."""
    n = len(chars)
    read = write = 0

    while read < n:
        char = chars[read]
        start = read
        while read < n and chars[read] == char:
            read += 1

        chars[write] = char
        write += 1

        count = read - start
        if count > 1:
            for digit in str(count):
                chars[write] = digit
                write += 1

    return write


def compress_groupby(chars: List[str]) -> int:
    """Simpler version using O(n) extra space."""
    out: List[str] = []
    for char, group in groupby(chars):
        out.append(char)
        count = sum(1 for _ in group)
        if count > 1:
            out.extend(str(count))
    chars[: len(out)] = out
    return len(out)


if __name__ == "__main__":
    cases = [
        ("aabbccc", "a2b2c3"),            # Example 1
        ("a", "a"),                       # Example 2
        ("a" + "b" * 12, "ab12"),         # Example 3
        ("abc", "abc"),                   # No repeats
        ("aa", "a2"),                     # Output exactly fills the input
        ("aaabbaa", "a3b2a2"),            # Same character in separate groups
        ("aAAa", "aA2a"),                 # Case-sensitive
        ("1112", "132"),                  # Digits as input characters
        ("z" * 10, "z10"),                # Two-digit boundary
        ("x" * 2000, "x2000"),            # Maximum length
    ]

    for solve in (compress, compress_groupby):
        for text, expected in cases:
            chars = list(text)
            length = solve(chars)
            assert length == len(expected), (solve.__name__, text, length)
            assert "".join(chars[:length]) == expected, (solve.__name__, text)

    print("All tests passed!")

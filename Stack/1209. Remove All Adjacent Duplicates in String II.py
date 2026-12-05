"""
1209. Remove All Adjacent Duplicates in String II
Difficulty: Medium
Topics: String, Stack

Problem:
You are given a string s and an integer k. A k duplicate removal consists of
choosing k adjacent and equal letters from s and removing them, causing the
left and the right side of the deleted substring to concatenate together.

We repeatedly make k duplicate removals on s until we no longer can.

Return the final string after all such duplicate removals have been made.
It is guaranteed that the answer is unique.

Example 1:
    Input: s = "abcd", k = 2
    Output: "abcd"
    Explanation: There's nothing to delete.

Example 2:
    Input: s = "deeedbbcccbdaa", k = 3
    Output: "aa"
    Explanation:
        First delete "eee" and "ccc", get "ddbbbdaa"
        Then delete "bbb", get "dddaa"
        Finally delete "ddd", get "aa"

Example 3:
    Input: s = "pbbcggttciiippooaais", k = 2
    Output: "ps"

Constraints:
    1 <= s.length <= 10^5
    2 <= k <= 10^4
    s only contains lowercase English letters.

Approach (Stack of [char, run_count]):
    Keep a stack where each entry is a character together with how many times
    it currently appears consecutively at the top of the "surviving" string.
    For each character c:
      - if the top entry has the same char, increment its count;
        otherwise push [c, 1].
      - if the top count reaches k, pop it — those k letters vanish.
    Popping exposes the previous run, so later characters automatically merge
    with it. This simulates the cascading removals in a single pass, because
    a removal can only ever join the run immediately to its left with the
    characters that come next — exactly what the stack top represents.
    Finally, expand every entry as char * count.

Complexity:
    Time:  O(n) — every character is pushed/incremented once and popped once.
    Space: O(n) — for the stack in the worst case (no removals).

Alternative (in-place two pointers + count array):
    Write characters into a list using a write pointer j, keeping counts[j]
    equal to the run length ending at j. When counts[j] == k, move j back by k.
    Same O(n) time, avoids tuples; shown below as remove_duplicates_two_pointer.
"""


def remove_duplicates(s: str, k: int) -> str:
    stack: list[list] = []  # [char, count]
    for c in s:
        if stack and stack[-1][0] == c:
            stack[-1][1] += 1
            if stack[-1][1] == k:
                stack.pop()
        else:
            stack.append([c, 1])
    return "".join(ch * cnt for ch, cnt in stack)


def remove_duplicates_two_pointer(s: str, k: int) -> str:
    chars = list(s)
    counts = [0] * len(s)
    j = 0
    for i in range(len(s)):
        chars[j] = chars[i]
        counts[j] = counts[j - 1] + 1 if j > 0 and chars[j - 1] == chars[j] else 1
        if counts[j] == k:
            j -= k
        j += 1
    return "".join(chars[:j])


if __name__ == "__main__":
    for fn in (remove_duplicates, remove_duplicates_two_pointer):
        assert fn("abcd", 2) == "abcd"
        assert fn("deeedbbcccbdaa", 3) == "aa"
        assert fn("pbbcggttciiippooaais", 2) == "ps"
        assert fn("a", 2) == "a"
        assert fn("aa", 2) == ""
        assert fn("aaaa", 2) == ""
        assert fn("aaa", 2) == "a"
        assert fn("abba", 2) == ""                 # cascade
        assert fn("yfttttfbbbbnnnnffbgffffgbbbbgssssgthyyyy", 4) == "ybth"
        assert fn("x" * 100000, 10000) == ""
    print("All tests passed!")

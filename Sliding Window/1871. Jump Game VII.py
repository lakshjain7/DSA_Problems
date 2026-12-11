"""
1871. Jump Game VII
Difficulty: Medium
Topics: String, Dynamic Programming, Sliding Window, Prefix Sum, BFS

Problem:
You are given a 0-indexed binary string s and two integers minJump and maxJump.
In the beginning, you are standing at index 0, which is equal to '0'. You can
move from index i to index j if the following conditions are fulfilled:
    - i + minJump <= j <= min(i + maxJump, s.length - 1), and
    - s[j] == '0'.
Return true if you can reach index s.length - 1 in s, or false otherwise.

Example 1:
    Input: s = "011010", minJump = 2, maxJump = 3
    Output: true
    Explanation: Move from index 0 to index 3, then from index 3 to index 5.

Example 2:
    Input: s = "01101110", minJump = 2, maxJump = 3
    Output: false

Constraints:
    2 <= s.length <= 10^5
    s[i] is either '0' or '1'.
    s[0] == '0'
    1 <= minJump <= maxJump < s.length

Approach (DP + sliding window count):
    reach[j] is True if index j is reachable. j is reachable iff s[j] == '0'
    and at least one reachable index i lies in the window
    [j - maxJump, j - minJump]. Instead of scanning the window each time
    (O(n * window)), keep a running count of reachable indices inside it:
      - when j advances, index j - minJump enters the window,
      - index j - maxJump - 1 leaves the window.
    Each index enters and leaves once, so the whole scan is linear.

    Why it works: the window for j is exactly the set of positions that can
    jump to j, so "count > 0" is the precise reachability condition.

Complexity:
    Time:  O(n)
    Space: O(n) for the reach array

Alternative (BFS with a "farthest explored" pointer):
    BFS from 0; for each popped i, only scan the new part of its jump range
    [max(i + minJump, farthest + 1), min(i + maxJump, n - 1)]. Every index is
    scanned at most once overall -> O(n) time, O(n) space.
"""
from collections import deque


class Solution:
    def canReach(self, s: str, minJump: int, maxJump: int) -> bool:
        n = len(s)
        if s[-1] != '0':
            return False
        reach = [False] * n
        reach[0] = True
        count = 0  # reachable indices in [j - maxJump, j - minJump]
        for j in range(1, n):
            if j - minJump >= 0 and reach[j - minJump]:
                count += 1
            if j - maxJump - 1 >= 0 and reach[j - maxJump - 1]:
                count -= 1
            reach[j] = count > 0 and s[j] == '0'
        return reach[-1]

    def canReachBFS(self, s: str, minJump: int, maxJump: int) -> bool:
        n = len(s)
        if s[-1] != '0':
            return False
        q = deque([0])
        farthest = 0  # every index <= farthest has already been considered
        while q:
            i = q.popleft()
            start = max(i + minJump, farthest + 1)
            end = min(i + maxJump, n - 1)
            for j in range(start, end + 1):
                if s[j] == '0':
                    if j == n - 1:
                        return True
                    q.append(j)
            farthest = max(farthest, end)
        return False


if __name__ == "__main__":
    sol = Solution()
    cases = [
        ("011010", 2, 3, True),
        ("01101110", 2, 3, False),
        ("00", 1, 1, True),
        ("01", 1, 1, False),
        ("0000000000", 8, 8, False),
        ("0000000000", 9, 9, True),
        ("00111010", 3, 5, False),
        ("0" * 100000, 1, 1, True),
        ("0" + "1" * 99998 + "0", 1, 99999, True),
    ]
    for s, lo, hi, exp in cases:
        assert sol.canReach(s, lo, hi) == exp, (s[:20], lo, hi)
        assert sol.canReachBFS(s, lo, hi) == exp, (s[:20], lo, hi)

    # Randomized cross-check against brute force
    import random
    def brute(s, lo, hi):
        n = len(s); r = [False] * n; r[0] = True
        for j in range(1, n):
            if s[j] == '0':
                r[j] = any(r[i] for i in range(max(0, j - hi), j - lo + 1))
        return r[-1]
    for _ in range(500):
        n = random.randint(2, 15)
        s = "0" + "".join(random.choice("01") for _ in range(n - 1))
        lo = random.randint(1, n - 1); hi = random.randint(lo, n - 1)
        assert sol.canReach(s, lo, hi) == brute(s, lo, hi) == sol.canReachBFS(s, lo, hi)
    print("All tests passed!")

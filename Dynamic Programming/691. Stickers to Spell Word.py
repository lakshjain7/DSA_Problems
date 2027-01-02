"""
691. Stickers to Spell Word
Difficulty: Hard
Topics: Array, String, Dynamic Programming, Backtracking, Bit Manipulation,
        Memoization, Bitmask

Problem
-------
You are given n types of stickers, each with a lowercase English word on it.
You may cut individual letters out of stickers and rearrange them to spell a
string target. Each sticker type is available in unlimited quantity.

Return the minimum number of stickers needed to spell target, or -1 if it is
impossible.

Example 1:
    Input:  stickers = ["with","example","science"], target = "thehat"
    Output: 3
    Explanation: use 2 "with" stickers and 1 "example" sticker.

Example 2:
    Input:  stickers = ["notice","possible"], target = "basicbasic"
    Output: -1
    Explanation: no sticker contains the letter 'a'.

Constraints
-----------
    * n == stickers.length
    * 1 <= n <= 50
    * 1 <= stickers[i].length <= 10
    * 1 <= target.length <= 15
    * stickers[i] and target consist of lowercase English letters.

Approach: bitmask DP over covered target positions
--------------------------------------------------
target has at most 15 letters, so the set of positions already spelled fits in
a bitmask with at most 2^15 states.

Let dp[mask] be the fewest stickers that cover the positions in mask, with
dp[0] = 0. From a reachable mask, apply one sticker: walk through target and let
each uncovered position consume a matching letter if the sticker still has one.
This gives a new mask, and dp[new] = min(dp[new], dp[mask] + 1).

Greedy use of the sticker is safe: an extra covered letter never hurts, and
which copy of a repeated letter gets covered is irrelevant because equal letters
are interchangeable.

Processing masks in increasing order is valid because applying a sticker only
sets bits, so every transition goes from a smaller mask to a larger one.

Pruning: the order in which stickers are used does not matter, so we can insist
that the next sticker covers the first uncovered position. Some sticker in any
optimal solution must cover it, so no optimal answer is lost.

Complexity
----------
Let n = len(stickers), T = len(target) and S = total letters in all stickers.
    Time:  O(2^T * n * T) in the worst case.
    Space: O(2^T + S).
"""

from collections import Counter
from functools import lru_cache
from typing import List


def min_stickers(stickers: List[str], target: str) -> int:
    """Bottom-up bitmask DP."""
    size = len(target)
    full = (1 << size) - 1
    unreachable = size + 1  # every useful sticker covers at least one letter
    dp = [unreachable] * (full + 1)
    dp[0] = 0
    sticker_counts = [Counter(sticker) for sticker in stickers]

    for mask in range(full):
        if dp[mask] == unreachable:
            continue
        first_open = next(i for i in range(size) if not mask >> i & 1)
        for counts in sticker_counts:
            if target[first_open] not in counts:
                continue
            remaining = dict(counts)
            new_mask = mask
            for i in range(first_open, size):
                if not mask >> i & 1 and remaining.get(target[i], 0) > 0:
                    remaining[target[i]] -= 1
                    new_mask |= 1 << i
            dp[new_mask] = min(dp[new_mask], dp[mask] + 1)

    return dp[full] if dp[full] != unreachable else -1


def min_stickers_memo(stickers: List[str], target: str) -> int:
    """
    Alternative: top-down memoization on the sorted string of letters still
    needed. Masks that leave the same multiset of letters share one state, so
    targets with repeated letters visit far fewer states.
    Worst-case time O(2^T * n * T), space O(2^T * T).
    """
    sticker_counts = [Counter(sticker) for sticker in stickers]

    @lru_cache(maxsize=None)
    def solve(needed: str) -> float:
        if not needed:
            return 0
        need = Counter(needed)
        best = float("inf")
        for counts in sticker_counts:
            if needed[0] in counts:
                rest = "".join(sorted((need - counts).elements()))
                best = min(best, 1 + solve(rest))
        return best

    answer = solve("".join(sorted(target)))
    return -1 if answer == float("inf") else int(answer)


if __name__ == "__main__":
    import random
    from itertools import combinations_with_replacement

    def brute_force(stickers: List[str], target: str) -> int:
        need = Counter(target)
        for used in range(1, len(target) + 1):
            for combo in combinations_with_replacement(stickers, used):
                if not need - Counter("".join(combo)):
                    return used
        return -1

    cases = [
        (["with", "example", "science"], "thehat", 3),
        (["notice", "possible"], "basicbasic", -1),
        (["a"], "a", 1),
        (["a"], "aaaaaaaaaaaaaaa", 15),     # longest target, one letter each
        (["abc"], "cba", 1),                # letters can be rearranged
        (["ab", "bc", "ca"], "abc", 2),
        (["aab", "b"], "aabbb", 3),         # repeated letters
        (["xyz"], "a", -1),
        # Taking the longest sticker first would need 3.
        (["abcd", "abe", "cdf"], "abcdef", 2),
    ]
    for solve_fn in (min_stickers, min_stickers_memo):
        for stickers, target, expected in cases:
            assert solve_fn(stickers, target) == expected, (
                solve_fn.__name__,
                stickers,
                target,
            )

    rng = random.Random(691)
    for _ in range(300):
        stickers = [
            "".join(rng.choices("abcd", k=rng.randint(1, 4)))
            for _ in range(rng.randint(1, 4))
        ]
        target = "".join(rng.choices("abcd", k=rng.randint(1, 6)))
        expected = brute_force(stickers, target)
        assert min_stickers(stickers, target) == expected
        assert min_stickers_memo(stickers, target) == expected

    print("All tests passed!")

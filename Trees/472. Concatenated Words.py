"""
472. Concatenated Words
Difficulty: Hard
Topics: Array, String, Dynamic Programming, Depth-First Search, Trie

Problem:
Given an array of strings words (without duplicates), return all the concatenated words
in the given list of words.

A concatenated word is defined as a string that is comprised entirely of at least two
shorter words (not necessarily distinct) in the given array.

Example 1:
    Input: words = ["cat","cats","catsdogcats","dog","dogcatsdog","hippopotamuses","rat","ratcatdogcat"]
    Output: ["catsdogcats","dogcatsdog","ratcatdogcat"]
    Explanation: "catsdogcats" = "cats"+"dog"+"cats";
                 "dogcatsdog" = "dog"+"cats"+"dog";
                 "ratcatdogcat" = "rat"+"cat"+"dog"+"cat".

Example 2:
    Input: words = ["cat","dog","catdog"]
    Output: ["catdog"]

Constraints:
    1 <= words.length <= 10^4
    1 <= words[i].length <= 30
    words[i] consists of only lowercase English letters.
    All the strings of words are unique.
    1 <= sum(words[i].length) <= 10^5

Approach (Trie + Word-Break DP):
    Insert every non-empty word into a trie. For each word w, run a word-break DP:
        dp[i] = number of dictionary pieces (max) / reachability that tile w[:i].
    From every reachable index i, walk the trie along w[i:]; each time we hit an
    end-of-word node at position j, mark dp[j] reachable with piece count dp[i]+1.
    w is concatenated iff w[len] is reachable with >= 2 pieces.

    Walking the trie from i enumerates *all* dictionary words starting at i in one
    pass of length <= 30, instead of slicing and hashing O(L) substrings separately.
    Requiring >= 2 pieces stops w from matching itself as a single piece, so we don't
    have to remove w from the trie.

Complexity (L = max word length <= 30, N = number of words):
    Time:  O(N * L^2) — for each word, from each start index walk at most L trie nodes.
    Space: O(sum of lengths) for the trie + O(L) DP per word.
"""

from functools import lru_cache
from typing import Dict, List


class TrieNode:
    __slots__ = ("children", "end")

    def __init__(self) -> None:
        self.children: Dict[str, "TrieNode"] = {}
        self.end = False


class Solution:
    def findAllConcatenatedWordsInADict(self, words: List[str]) -> List[str]:
        root = TrieNode()
        for w in words:
            if not w:
                continue
            node = root
            for ch in w:
                node = node.children.setdefault(ch, TrieNode())
            node.end = True

        res: List[str] = []
        for w in words:
            n = len(w)
            if n == 0:
                continue
            # pieces[i] = max number of dictionary words tiling w[:i]; -1 = unreachable
            pieces = [-1] * (n + 1)
            pieces[0] = 0
            for i in range(n):
                if pieces[i] < 0:
                    continue
                node = root
                for j in range(i, n):
                    node = node.children.get(w[j])
                    if node is None:
                        break
                    if node.end and pieces[i] + 1 > pieces[j + 1]:
                        pieces[j + 1] = pieces[i] + 1
            if pieces[n] >= 2:
                res.append(w)
        return res

    # Alternative: sort by length, and word-break each word using only the strictly
    # shorter words seen so far (hash set + memoised DFS). Any concatenated word must
    # be built from shorter words, so the "at least two" rule is automatic.
    # Time O(N * L^3) worst-case due to substring hashing, but simple.
    def findAllConcatenatedWordsSet(self, words: List[str]) -> List[str]:
        seen: set = set()
        res: List[str] = []
        for w in sorted(words, key=len):
            if not w:
                continue

            @lru_cache(maxsize=None)
            def can(i: int) -> bool:
                if i == len(w):
                    return True
                return any(w[i:j] in seen and can(j) for j in range(i + 1, len(w) + 1))

            if seen and can(0):
                res.append(w)
            seen.add(w)
        return res


def _brute(words: List[str]) -> List[str]:
    ws = set(w for w in words if w)

    def split(w: str, k: int) -> bool:
        # can w be split into >= k pieces from ws?
        if not w:
            return k <= 0
        return any(w[:j] in ws and split(w[j:], k - 1) for j in range(1, len(w) + 1))

    return [w for w in words if w and split(w, 2)]


if __name__ == "__main__":
    import random

    s = Solution()
    cases = [
        (
            ["cat", "cats", "catsdogcats", "dog", "dogcatsdog", "hippopotamuses", "rat", "ratcatdogcat"],
            ["catsdogcats", "dogcatsdog", "ratcatdogcat"],
        ),
        (["cat", "dog", "catdog"], ["catdog"]),
        (["a"], []),
        (["a", "aa", "aaa", "aaaa"], ["aa", "aaa", "aaaa"]),
        (["", "a", "b", "ab"], ["ab"]),  # empty string must not help
        (["abc", "def", "abcdefx"], []),
        (["ab", "abab", "ababab", "ba"], ["abab", "ababab"]),
    ]
    for words, expected in cases:
        assert sorted(s.findAllConcatenatedWordsInADict(words)) == sorted(expected), (words, "trie")
        assert sorted(s.findAllConcatenatedWordsSet(words)) == sorted(expected), (words, "set")

    for _ in range(300):
        pool = list({"".join(random.choice("ab") for _ in range(random.randint(1, 6)))
                     for _ in range(random.randint(1, 10))})
        exp = sorted(_brute(pool))
        assert sorted(s.findAllConcatenatedWordsInADict(pool)) == exp, pool
        assert sorted(s.findAllConcatenatedWordsSet(pool)) == exp, pool

    print("All tests passed for 472. Concatenated Words")

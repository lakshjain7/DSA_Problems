"""
2140. Solving Questions With Brainpower
Difficulty: Medium
Topics: Array, Dynamic Programming

Problem:
You are given a 0-indexed 2D integer array questions where
questions[i] = [points_i, brainpower_i].

The array describes the questions of an exam, where you have to process the
questions in order (i.e., starting from question 0) and make a decision
whether to solve or skip each question. Solving question i will earn you
points_i points but you will be unable to solve each of the next
brainpower_i questions. If you skip question i, you get to make the decision
on the next question.

For example, given questions = [[3, 2], [4, 3], [4, 4], [2, 5]]:
  - If question 0 is solved, you will earn 3 points but you will be unable to
    solve questions 1 and 2.
  - If instead, question 0 is skipped and question 1 is solved, you will earn
    4 points but you will be unable to solve questions 2 and 3.

Return the maximum points you can earn for the exam.

Example 1:
    Input: questions = [[3,2],[4,3],[4,4],[2,5]]
    Output: 5
    Explanation: Solve questions 0 and 3 -> 3 + 2 = 5.

Example 2:
    Input: questions = [[1,1],[2,2],[3,3],[4,4],[5,5]]
    Output: 7
    Explanation: Solve questions 1 and 4 -> 2 + 5 = 7.

Constraints:
    1 <= questions.length <= 10^5
    questions[i].length == 2
    1 <= points_i, brainpower_i <= 10^5

Approach (Backward DP / "take or skip" with a jump):
    Let dp[i] = max points obtainable from questions i..n-1.
        skip  : dp[i + 1]
        solve : points_i + dp[i + 1 + brainpower_i]   (0 if past the end)
        dp[i] = max(skip, solve)
    Answer is dp[0].

    Why backward? The decision at i depends on states to its RIGHT (the jump
    lands at i + 1 + b_i). Iterating from the end means those states are
    already final. A forward formulation is awkward because "which earlier
    question blocked me" is not a local property, while "where do I land
    after solving" is.

Complexity:
    Time:  O(n) — one pass.
    Space: O(n) for dp (cannot be reduced to O(1) because jumps are arbitrary).

Alternative (Forward "push" DP):
    best[i] = best score achievable when we are FREE to act at question i.
    From i we push: best[i+1] = max(best[i+1], best[i])           (skip)
                    best[j]   = max(best[j], best[i] + p_i), j = min(n, i+1+b_i)
    Answer best[n]. Same O(n) complexity, useful when thinking left-to-right.
"""

from typing import List


def most_points(questions: List[List[int]]) -> int:
    n = len(questions)
    dp = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        points, brain = questions[i]
        nxt = i + 1 + brain
        solve = points + (dp[nxt] if nxt < n else 0)
        dp[i] = max(dp[i + 1], solve)
    return dp[0]


def most_points_forward(questions: List[List[int]]) -> int:
    """Alternative: forward push DP."""
    n = len(questions)
    best = [0] * (n + 1)
    for i in range(n):
        points, brain = questions[i]
        best[i + 1] = max(best[i + 1], best[i])
        j = min(n, i + 1 + brain)
        best[j] = max(best[j], best[i] + points)
    return best[n]


def _brute(questions: List[List[int]]) -> int:
    n = len(questions)
    res = 0
    for mask in range(1 << n):
        ok, total, blocked_until = True, 0, -1
        for i in range(n):
            if mask >> i & 1:
                if i <= blocked_until:
                    ok = False
                    break
                total += questions[i][0]
                blocked_until = i + questions[i][1]
        if ok:
            res = max(res, total)
    return res


if __name__ == "__main__":
    for fn in (most_points, most_points_forward):
        assert fn([[3, 2], [4, 3], [4, 4], [2, 5]]) == 5
        assert fn([[1, 1], [2, 2], [3, 3], [4, 4], [5, 5]]) == 7
        # Single question
        assert fn([[10, 1]]) == 10
        # Huge brainpower — only one can be taken; pick the max
        assert fn([[5, 100], [9, 100], [3, 100]]) == 9
        # Brainpower 1 everywhere — like house robber on points
        assert fn([[2, 1], [7, 1], [9, 1], [3, 1], [1, 1]]) == 12
        # Big values
        assert fn([[10**5, 1]] * 4) == 2 * 10**5

    import random
    random.seed(2140)
    for _ in range(300):
        n = random.randint(1, 10)
        q = [[random.randint(1, 20), random.randint(1, 4)] for _ in range(n)]
        expected = _brute(q)
        assert most_points(q) == expected, q
        assert most_points_forward(q) == expected, q

    print("All tests passed for 2140. Solving Questions With Brainpower")

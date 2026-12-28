"""
838. Push Dominoes
Difficulty: Medium
Topics: Two Pointers, String, Dynamic Programming

Problem
-------
There are n dominoes standing upright in a line. At time zero, some of them are
simultaneously pushed to the left or to the right.

Each second, a domino falling left pushes the neighbour on its left, and a
domino falling right pushes the neighbour on its right. A standing domino that
is hit from both sides at the same time stays upright. A falling domino adds no
extra force to a domino that is already falling or has fallen.

Given a string `dominoes` where
    'L' = pushed left, 'R' = pushed right, '.' = not pushed,
return a string describing the final state.

Example 1:
    Input:  dominoes = "RR.L"
    Output: "RR.L"
    Explanation: The first domino adds no extra force to the second, and the
    third is hit from both sides at once.

Example 2:
    Input:  dominoes = ".L.R...LR..L.."
    Output: "LL.RR.LLRRLL.."

Constraints:
    n == dominoes.length
    1 <= n <= 10^5
    dominoes[i] is 'L', 'R' or '.'

Approach: two pointers over consecutive pushed dominoes
-------------------------------------------------------
The fate of a run of dots depends only on the pushed domino on each side of it.
Add a virtual 'L' before the string and a virtual 'R' after it (neither one
pushes into the string), then look at each adjacent pair (left, right):

    L ... L  -> the run falls left
    R ... R  -> the run falls right
    L ... R  -> nothing reaches the run, it stays upright
    R ... L  -> both halves fall inwards; the middle stays up if the run is odd

`left` marks the previous pushed domino while `right` scans for the next one.

Complexity
----------
Time:  O(n), each character is scanned once and written once.
Space: O(n) for the output.

Alternative: signed forces
--------------------------
Sweep right adding a force that starts at n on 'R' and decays by 1 per step,
then sweep left subtracting the same for 'L'. The sign of the net force is the
direction. Also O(n) time and O(n) space.
"""

from typing import List


def push_dominoes(dominoes: str) -> str:
    """Two-pointer solution: resolve each gap between pushed dominoes."""
    padded = "L" + dominoes + "R"
    result: List[str] = []
    left = 0

    for right in range(1, len(padded)):
        if padded[right] == ".":
            continue

        gap = right - left - 1
        if left > 0:  # skip the virtual 'L'
            result.append(padded[left])

        if padded[left] == padded[right]:
            result.append(padded[left] * gap)
        elif padded[left] == "L":  # L ... R
            result.append("." * gap)
        else:  # R ... L
            half = gap // 2
            result.append("R" * half + "." * (gap % 2) + "L" * half)

        left = right

    return "".join(result)


def push_dominoes_forces(dominoes: str) -> str:
    """Alternative: compare decaying forces from both directions."""
    n = len(dominoes)
    net = [0] * n

    force = 0
    for i in range(n):
        if dominoes[i] == "R":
            force = n
        elif dominoes[i] == "L":
            force = 0
        else:
            force = max(force - 1, 0)
        net[i] += force

    force = 0
    for i in range(n - 1, -1, -1):
        if dominoes[i] == "L":
            force = n
        elif dominoes[i] == "R":
            force = 0
        else:
            force = max(force - 1, 0)
        net[i] -= force

    return "".join("R" if f > 0 else "L" if f < 0 else "." for f in net)


if __name__ == "__main__":
    cases = [
        ("RR.L", "RR.L"),
        (".L.R...LR..L..", "LL.RR.LLRRLL.."),
        (".", "."),
        ("L", "L"),
        ("R", "R"),
        ("....", "...."),
        ("R...", "RRRR"),
        ("...L", "LLLL"),
        ("L..R", "L..R"),
        ("R..L", "RRLL"),
        ("R...L", "RR.LL"),
        ("RL", "RL"),
        ("R.R.L.L", "RRR.LLL"),
    ]
    for solve in (push_dominoes, push_dominoes_forces):
        for state, expected in cases:
            assert solve(state) == expected, (solve.__name__, state)
        assert solve("R" + "." * 99_999) == "R" * 100_000

    print("All tests passed for 838. Push Dominoes")

"""
726. Number of Atoms
Difficulty: Hard
Topics: Hash Table, String, Stack, Sorting

Problem:
Given a string formula representing a chemical formula, return the count of each
atom.
    - An element name starts with an uppercase letter followed by zero or more
      lowercase letters.
    - One or more digits may follow an element to give its count. A count of 1
      is never written ("H2O" is valid, "H1O2" is not).
    - Formulas can be concatenated: "H2O2He3Mg4".
    - A formula in parentheses, optionally followed by a count, is also a
      formula: "(H2O2)" and "(H2O2)3".
Return the element names in sorted order, each followed by its count when that
count is greater than 1, joined into one string.

Example 1:
    Input:  formula = "H2O"
    Output: "H2O"

Example 2:
    Input:  formula = "Mg(OH)2"
    Output: "H2MgO2"

Example 3:
    Input:  formula = "K4(ON(SO3)2)2"
    Output: "K4N2O14S4"

Constraints:
    - 1 <= formula.length <= 1000
    - formula consists of English letters, digits, '(' and ')'
    - formula is always valid
    - All values in the output fit in a 32-bit integer

Approach (stack of counters):
    Keep one counter per open parenthesis level; the top of the stack belongs to
    the innermost group still open.
    - '(' pushes an empty counter.
    - ')' reads the multiplier after it, pops the top counter and adds its
      counts, scaled by the multiplier, to the counter below.
    - An element name reads its optional count and adds it to the top counter.
    A group is finished exactly when its ')' is reached, so its multiplier is
    applied once to everything inside it, including nested groups that were
    already merged. At the end the only counter left holds the totals.

    Time:  O(n * d + k log k), where d is the nesting depth and k is the number
           of distinct elements (O(n^2) in the worst case)
    Space: O(n)

Alternative (scan right to left with a running multiplier):
    From the right, a group's multiplier is seen before its contents. Keep the
    product of all enclosing multipliers: multiply it in at ')' and restore the
    previous value at '('. Each atom is then counted once, with no merging.

    Time:  O(n + k log k)
    Space: O(n)
"""

from collections import defaultdict
from typing import DefaultDict, Dict, List, Tuple


def format_counts(counts: Dict[str, int]) -> str:
    """Join sorted element names with their counts, omitting counts of 1."""
    return "".join(
        name + (str(counts[name]) if counts[name] > 1 else "")
        for name in sorted(counts)
    )


def count_of_atoms(formula: str) -> str:
    """Stack of counters, scanning left to right."""
    n = len(formula)

    def read_number(i: int) -> Tuple[int, int]:
        """Return (number starting at i or 1 if absent, next index)."""
        start = i
        while i < n and formula[i].isdigit():
            i += 1
        return (int(formula[start:i]) if i > start else 1), i

    stack: List[DefaultDict[str, int]] = [defaultdict(int)]
    i = 0
    while i < n:
        if formula[i] == "(":
            stack.append(defaultdict(int))
            i += 1
        elif formula[i] == ")":
            multiplier, i = read_number(i + 1)
            group = stack.pop()
            for name, count in group.items():
                stack[-1][name] += count * multiplier
        else:
            start = i
            i += 1
            while i < n and formula[i].islower():
                i += 1
            name = formula[start:i]
            count, i = read_number(i)
            stack[-1][name] += count

    return format_counts(stack[0])


def count_of_atoms_reverse(formula: str) -> str:
    """Running multiplier, scanning right to left."""
    counts: DefaultDict[str, int] = defaultdict(int)
    multipliers = [1]  # top = product of all enclosing group multipliers
    number = 1  # count that applies to the next element or group
    i = len(formula) - 1

    while i >= 0:
        end = i + 1
        if formula[i].isdigit():
            while formula[i - 1].isdigit():
                i -= 1
            number = int(formula[i:end])
        elif formula[i] == ")":
            multipliers.append(multipliers[-1] * number)
            number = 1
        elif formula[i] == "(":
            multipliers.pop()
        else:
            while formula[i].islower():
                i -= 1
            counts[formula[i:end]] += number * multipliers[-1]
            number = 1
        i -= 1

    return format_counts(counts)


if __name__ == "__main__":
    cases = [
        ("H2O", "H2O"),
        ("Mg(OH)2", "H2MgO2"),
        ("K4(ON(SO3)2)2", "K4N2O14S4"),
        ("H", "H"),                          # single atom
        ("Be32", "Be32"),                    # two letters, two digits
        ("(H)", "H"),                        # group without a multiplier
        ("((H2)3)4", "H24"),                 # nested multipliers
        ("(H2O2)3", "H6O6"),
        ("H2O2He3Mg4", "H2He3Mg4O2"),        # "H" sorts before "He"
        ("CH3(CH2)10CH3", "C12H26"),         # element repeated across groups
        ("(NH4)2SO4", "H8N2O4S"),
        ("CoCO", "CCoO"),                    # "Co" versus "C" + "O"
        ("(" * 400 + "H" + ")" * 400, "H"),  # deep nesting
    ]
    for solve in (count_of_atoms, count_of_atoms_reverse):
        for formula, expected in cases:
            assert solve(formula) == expected, (solve.__name__, formula)

    print("All tests passed!")

"""
990. Satisfiability of Equality Equations
Difficulty: Medium
Topics: Array, String, Union Find, Graph

Problem:
You are given an array of strings `equations` that represent relationships
between variables where each string equations[i] is of length 4 and takes one
of two different forms: "xi==yi" or "xi!=yi". Here, xi and yi are lowercase
letters (not necessarily different) that represent one-letter variable names.

Return true if it is possible to assign integers to variable names so as to
satisfy all the given equations, or false otherwise.

Example 1:
    Input: equations = ["a==b","b!=a"]
    Output: false
    Explanation: If we assign say, a = 1 and b = 1, then the first equation is
    satisfied, but not the second. There is no way to assign the variables to
    satisfy both equations.

Example 2:
    Input: equations = ["b==a","a==b"]
    Output: true

Constraints:
    1 <= equations.length <= 500
    equations[i].length == 4
    equations[i][0] is a lowercase letter.
    equations[i][1] is either '=' or '!'.
    equations[i][2] is '='.
    equations[i][3] is a lowercase letter.

Approach (Union-Find, two passes):
    Equality is an equivalence relation (reflexive, symmetric, transitive), so
    all variables linked by "==" chains must share one value -> they form
    connected components. 
    Pass 1: union every "x==y" pair.
    Pass 2: for every "x!=y", if find(x) == find(y) the two variables are
    forced equal yet required different -> contradiction, return False.
    Processing all equalities first matters: an inequality seen early can be
    violated by an equality that appears later in the list.
    If no contradiction is found, assign each component a distinct integer
    and every equation holds.

Complexity:
    Time:  O(n * α(26)) ≈ O(n), n = number of equations.
    Space: O(26) = O(1) for the parent array.

Alternative (Graph coloring via DFS):
    Build an undirected graph from "==" edges, label each connected component
    with DFS, then check every "!=" pair has different labels. Same O(n).
"""
from typing import List


class Solution:
    def equationsPossible(self, equations: List[str]) -> bool:
        parent = list(range(26))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving
                x = parent[x]
            return x

        for eq in equations:
            if eq[1] == "=":
                a, b = ord(eq[0]) - 97, ord(eq[3]) - 97
                parent[find(a)] = find(b)

        for eq in equations:
            if eq[1] == "!":
                a, b = ord(eq[0]) - 97, ord(eq[3]) - 97
                if find(a) == find(b):
                    return False
        return True

    def equationsPossibleDFS(self, equations: List[str]) -> bool:
        graph = {chr(97 + i): [] for i in range(26)}
        for eq in equations:
            if eq[1] == "=":
                graph[eq[0]].append(eq[3])
                graph[eq[3]].append(eq[0])

        color = {}
        for c in graph:
            if c in color:
                continue
            stack = [c]
            color[c] = c
            while stack:
                u = stack.pop()
                for v in graph[u]:
                    if v not in color:
                        color[v] = c
                        stack.append(v)

        return all(color[eq[0]] != color[eq[3]] for eq in equations if eq[1] == "!")


if __name__ == "__main__":
    s = Solution()
    cases = [
        (["a==b", "b!=a"], False),
        (["b==a", "a==b"], True),
        (["a==b", "b==c", "a==c"], True),
        (["a==b", "b!=c", "c==a"], False),   # inequality before contradicting equality
        (["c==c", "b==d", "x!=z"], True),
        (["a!=a"], False),                    # self-inequality
        (["a==a"], True),
        (["a!=b", "b!=c", "c!=a"], True),
        (["a==b", "c==d", "b==c", "a!=d"], False),
    ]
    for eqs, expected in cases:
        assert s.equationsPossible(eqs) == expected, eqs
        assert s.equationsPossibleDFS(eqs) == expected, eqs
    print("All tests passed for 990. Satisfiability of Equality Equations")

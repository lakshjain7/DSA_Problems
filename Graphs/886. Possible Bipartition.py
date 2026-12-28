"""
886. Possible Bipartition
Difficulty: Medium
Topics: Graph, Breadth-First Search, Depth-First Search, Union-Find

Problem
-------
A group of n people, labelled 1 to n, must be split into two groups of any size
(a group may be empty). Some people dislike each other and must not be placed
in the same group.

Given the integer n and an array `dislikes` where dislikes[i] = [a_i, b_i]
means that person a_i and person b_i dislike each other, return True if
everyone can be split into two groups this way, otherwise False.

Example 1:
    Input:  n = 4, dislikes = [[1,2],[1,3],[2,4]]
    Output: True
    Explanation: Group 1 is [1,4] and group 2 is [2,3].

Example 2:
    Input:  n = 3, dislikes = [[1,2],[1,3],[2,3]]
    Output: False
    Explanation: Three people who all dislike each other need three groups.

Constraints:
    1 <= n <= 2000
    0 <= dislikes.length <= 10^4
    dislikes[i].length == 2
    1 <= a_i < b_i <= n
    All pairs in dislikes are unique.

Approach: BFS two-colouring
---------------------------
Treat people as nodes and dislikes as undirected edges. A valid split exists
exactly when the graph is bipartite, i.e. it has no odd-length cycle.

Start a BFS from every uncoloured person, since the graph may be disconnected.
Give the start colour 1 and every neighbour the opposite colour. Once the start
is fixed, all other colours in its component are forced, so an edge joining two
people of the same colour proves that no valid split exists. Swapping the
colours of a component changes nothing, so the starting colour is arbitrary.

Complexity (E = len(dislikes))
------------------------------
Time:  O(n + E), each node and edge is processed a constant number of times.
Space: O(n + E) for the adjacency list, colours and queue.

Alternative: union-find
-----------------------
Everyone disliked by a person must share one group. For each edge (a, b), join
b with the other enemies of a, and a with the other enemies of b. If a and b
ever have the same root, the split is impossible.
Time O(n + E * alpha(n)) amortised, space O(n).
"""

from collections import deque
from typing import Deque, List


def possible_bipartition(n: int, dislikes: List[List[int]]) -> bool:
    """BFS two-colouring of the dislike graph."""
    graph: List[List[int]] = [[] for _ in range(n + 1)]
    for a, b in dislikes:
        graph[a].append(b)
        graph[b].append(a)

    colour = [0] * (n + 1)  # 0 = unassigned, 1 and -1 = the two groups

    for start in range(1, n + 1):
        if colour[start]:
            continue
        colour[start] = 1
        queue: Deque[int] = deque([start])
        while queue:
            person = queue.popleft()
            for other in graph[person]:
                if colour[other] == colour[person]:
                    return False
                if colour[other] == 0:
                    colour[other] = -colour[person]
                    queue.append(other)

    return True


def possible_bipartition_union_find(n: int, dislikes: List[List[int]]) -> bool:
    """Alternative: union all enemies of the same person."""
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    enemy = [0] * (n + 1)  # one known enemy per person, 0 = none yet

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        root_x, root_y = find(x), find(y)
        if root_x == root_y:
            return
        if size[root_x] < size[root_y]:
            root_x, root_y = root_y, root_x
        parent[root_y] = root_x
        size[root_x] += size[root_y]

    for a, b in dislikes:
        if find(a) == find(b):
            return False
        if enemy[a]:
            union(enemy[a], b)
        else:
            enemy[a] = b
        if enemy[b]:
            union(enemy[b], a)
        else:
            enemy[b] = a

    return True


if __name__ == "__main__":
    path = [[i, i + 1] for i in range(1, 2000)]
    cases = [
        (4, [[1, 2], [1, 3], [2, 4]], True),
        (3, [[1, 2], [1, 3], [2, 3]], False),
        (1, [], True),
        (5, [], True),
        (2, [[1, 2]], True),
        # Odd cycle of length 5, then even cycle of length 4
        (5, [[1, 2], [2, 3], [3, 4], [4, 5], [1, 5]], False),
        (4, [[1, 2], [2, 3], [3, 4], [1, 4]], True),
        # Disconnected: the conflict is only in the second component
        (5, [[1, 2], [3, 4], [4, 5], [3, 5]], False),
        # Two components joined by a later edge
        (4, [[1, 2], [3, 4], [2, 3]], True),
        # Long path, then the same path closed into even and odd cycles
        (2000, path, True),
        (2000, path + [[1, 2000]], True),
        (2000, path + [[1, 1999]], False),
    ]
    for solve in (possible_bipartition, possible_bipartition_union_find):
        for people, pairs, expected in cases:
            assert solve(people, pairs) is expected, (solve.__name__, people)

    print("All tests passed for 886. Possible Bipartition")

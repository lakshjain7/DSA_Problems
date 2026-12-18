"""
1462. Course Schedule IV
Difficulty: Medium
Topics: Graph, Depth-First Search, Breadth-First Search, Topological Sort

Problem
-------
There are a total of numCourses courses you have to take, labeled from 0 to
numCourses - 1. You are given an array prerequisites where
prerequisites[i] = [ai, bi] indicates that you must take course ai first if
you want to take course bi.

For example, the pair [0, 1] indicates that you have to take course 0 before
you can take course 1.

Prerequisites can also be indirect. If course a is a prerequisite of course
b, and course b is a prerequisite of course c, then course a is a
prerequisite of course c.

You are also given an array queries where queries[j] = [uj, vj]. For the jth
query, you should answer whether course uj is a prerequisite of course vj or
not.

Return a boolean array answer, where answer[j] is the answer to the jth query.

Example 1:
    Input: numCourses = 2, prerequisites = [[1,0]], queries = [[0,1],[1,0]]
    Output: [false,true]

Example 2:
    Input: numCourses = 2, prerequisites = [], queries = [[1,0],[0,1]]
    Output: [false,false]

Example 3:
    Input: numCourses = 3, prerequisites = [[1,2],[1,0],[2,0]],
           queries = [[1,0],[1,2]]
    Output: [true,true]

Constraints:
    2 <= numCourses <= 100
    0 <= prerequisites.length <= (numCourses * (numCourses - 1) / 2)
    prerequisites[i].length == 2
    0 <= ai, bi <= numCourses - 1
    ai != bi
    All the pairs [ai, bi] are unique.
    The prerequisites graph has no cycles.
    1 <= queries.length <= 10^4
    0 <= ui, vi <= numCourses - 1
    ui != vi

Approach (Kahn's topological sort + propagating ancestor bitsets)
-----------------------------------------------------------------
Answering 10^4 queries with a fresh BFS each is wasteful; precompute the full
reachability relation once.

Let anc[v] be a bitmask of every course that is a (direct or indirect)
prerequisite of v. Process nodes in topological order (Kahn's algorithm).
When we pop u and relax edge u -> v, every ancestor of u, plus u itself, is
an ancestor of v:  anc[v] |= anc[u] | (1 << u).
Because u is popped only after all its own prerequisites, anc[u] is final by
then, so anc[v] is complete once v is popped.

Query (u, v) is then a single bit test: (anc[v] >> u) & 1.

Complexity
----------
Time:  O(V + E) big-int OR operations, each O(V / 64) -> O((V+E)*V/64),
       plus O(Q) for queries.
Space: O(V^2) bits for the ancestor sets, O(V + E) for the graph.

Alternative (Floyd–Warshall transitive closure)
-----------------------------------------------
reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j]) for every k.
O(V^3) = 10^6 with V <= 100 — simple and perfectly fine here.
"""
from collections import deque
from typing import List


def check_if_prerequisite(num_courses: int,
                          prerequisites: List[List[int]],
                          queries: List[List[int]]) -> List[bool]:
    adj: List[List[int]] = [[] for _ in range(num_courses)]
    indeg = [0] * num_courses
    for a, b in prerequisites:
        adj[a].append(b)
        indeg[b] += 1

    anc = [0] * num_courses
    q = deque(i for i in range(num_courses) if indeg[i] == 0)
    while q:
        u = q.popleft()
        carry = anc[u] | (1 << u)
        for v in adj[u]:
            anc[v] |= carry
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    return [bool((anc[v] >> u) & 1) for u, v in queries]


def check_if_prerequisite_floyd(num_courses: int,
                                prerequisites: List[List[int]],
                                queries: List[List[int]]) -> List[bool]:
    reach = [[False] * num_courses for _ in range(num_courses)]
    for a, b in prerequisites:
        reach[a][b] = True
    for k in range(num_courses):
        rk = reach[k]
        for i in range(num_courses):
            if reach[i][k]:
                ri = reach[i]
                for j in range(num_courses):
                    if rk[j]:
                        ri[j] = True
    return [reach[u][v] for u, v in queries]


if __name__ == "__main__":
    for f in (check_if_prerequisite, check_if_prerequisite_floyd):
        assert f(2, [[1, 0]], [[0, 1], [1, 0]]) == [False, True]
        assert f(2, [], [[1, 0], [0, 1]]) == [False, False]
        assert f(3, [[1, 2], [1, 0], [2, 0]], [[1, 0], [1, 2]]) == [True, True]
        # chain 0->1->2->3->4: transitive reachability
        chain = [[i, i + 1] for i in range(4)]
        assert f(5, chain, [[0, 4], [4, 0], [1, 3], [2, 2 + 1]]) == [True, False, True, True]
        # diamond 0->1, 0->2, 1->3, 2->3; 1 and 2 unrelated
        diamond = [[0, 1], [0, 2], [1, 3], [2, 3]]
        assert f(4, diamond, [[0, 3], [1, 2], [2, 1], [3, 0]]) == [True, False, False, False]
        # disconnected components
        assert f(4, [[0, 1], [2, 3]], [[0, 3], [2, 3], [0, 1]]) == [False, True, True]
    print("All tests passed for 1462. Course Schedule IV")

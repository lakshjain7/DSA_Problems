"""
1026. Maximum Difference Between Node and Ancestor
Difficulty: Medium
Topics: Tree, Depth-First Search, Binary Tree

Problem:
Given the root of a binary tree, find the maximum value v for which there
exist different nodes a and b where v = |a.val - b.val| and a is an ancestor
of b.

A node a is an ancestor of b if either: any child of a is equal to b, or any
child of a is an ancestor of b.

Example 1:
    Input: root = [8,3,10,1,6,null,14,null,null,4,7,13]
    Output: 7
    Explanation: Among all ancestor/descendant differences, the maximum is
    |8 - 1| = 7.

Example 2:
    Input: root = [1,null,2,null,0,3]
    Output: 3

Constraints:
    - The number of nodes in the tree is in the range [2, 5000].
    - 0 <= Node.val <= 10^5

Approach (top-down DFS carrying path min/max):
    For any node b, the best ancestor a to pair it with is either the
    smallest or the largest value on the root-to-b path. So pass down the
    running minimum and maximum of the current path. When we reach a null
    child, the path is complete and (max - min) is the largest difference
    achievable between any two nodes on that path - and any two nodes on a
    single root-to-leaf path are in an ancestor/descendant relationship.
    The answer is the maximum of (max - min) over all root-to-leaf paths.

Complexity:
    Time:  O(n)  - each node visited once.
    Space: O(h)  - recursion depth, h = tree height (O(n) worst case).

Alternative (bottom-up):
    Each subtree returns its (min, max). At each node, compare node.val with
    the min and max of its children's subtrees. Same complexity; shown below
    as an iterative version to avoid recursion limits on skewed trees.
"""

from collections import deque
from typing import List, Optional


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None):
        self.val = val
        self.left = left
        self.right = right


class Solution:
    def maxAncestorDiff(self, root: Optional[TreeNode]) -> int:
        def dfs(node: Optional[TreeNode], lo: int, hi: int) -> int:
            if not node:
                return hi - lo
            lo = min(lo, node.val)
            hi = max(hi, node.val)
            return max(dfs(node.left, lo, hi), dfs(node.right, lo, hi))

        if not root:
            return 0
        return dfs(root, root.val, root.val)


class SolutionIterative:
    """Iterative DFS with an explicit stack of (node, path_min, path_max)."""

    def maxAncestorDiff(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        best = 0
        stack = [(root, root.val, root.val)]
        while stack:
            node, lo, hi = stack.pop()
            lo, hi = min(lo, node.val), max(hi, node.val)
            best = max(best, hi - lo)
            if node.left:
                stack.append((node.left, lo, hi))
            if node.right:
                stack.append((node.right, lo, hi))
        return best


def build(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Build a tree from LeetCode level-order list representation."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            q.append(node.right)
        i += 1
    return root


if __name__ == "__main__":
    cases = [
        ([8, 3, 10, 1, 6, None, 14, None, None, 4, 7, 13], 7),
        ([1, None, 2, None, 0, 3], 3),
        ([1, 2], 1),                       # minimum size
        ([5, 5, 5], 0),                    # all equal
        ([0, None, 100000], 100000),       # max value range
        ([2, 1, 3, None, None, None, 9, 0], 9),  # 9-0 on the right path
    ]
    for vals, expected in cases:
        for sol in (Solution(), SolutionIterative()):
            got = sol.maxAncestorDiff(build(vals))
            assert got == expected, (type(sol).__name__, vals, got, expected)

    # Deep skewed tree (iterative handles it without recursion limits)
    root = TreeNode(0)
    cur = root
    for v in range(1, 5000):
        cur.right = TreeNode(v)
        cur = cur.right
    assert SolutionIterative().maxAncestorDiff(root) == 4999

    print("All tests passed!")

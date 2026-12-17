"""
1339. Maximum Product of Splitted Binary Tree
Difficulty: Medium
Topics: Tree, Depth-First Search, Binary Tree

Problem:
Given the root of a binary tree, split the binary tree into two subtrees by
removing one edge such that the product of the sums of the subtrees is
maximized.

Return the maximum product of the sums of the two subtrees. Since the answer
may be too large, return it modulo 10^9 + 7.

Note that you need to maximize the answer before taking the mod and not after
taking it.

Example 1:
    Input: root = [1,2,3,4,5,6]
    Output: 110
    Explanation: Remove the edge above node 2 -> sums 11 and 10. 11 * 10 = 110.

Example 2:
    Input: root = [1,null,2,3,4,null,null,5,6]
    Output: 90
    Explanation: Remove the edge above node 4 -> sums 15 and 6. 15 * 6 = 90.

Constraints:
    - The number of nodes in the tree is in the range [2, 5 * 10^4].
    - 1 <= Node.val <= 10^4

Approach (two-pass DFS / subtree sums):
    Removing the edge above a node `v` splits the tree into
    (subtree_sum(v), total - subtree_sum(v)). So every possible split is
    described by one subtree sum. A post-order DFS computes all subtree sums
    in one pass (collecting them in a list); the total is the root's sum.
    Then the answer is max(s * (total - s)) over all collected s. Python ints
    are arbitrary precision, so we maximise first and take the mod last.

    Small optimisation: s * (total - s) is maximised when s is closest to
    total / 2, so we could just look for that s; we compute the product
    directly for clarity.

Complexity:
    Time:  O(n) - each node visited once, then one pass over n sums.
    Space: O(n) - the list of subtree sums plus recursion / explicit stack.

Alternative:
    Iterative post-order DFS with an explicit stack (avoids Python's recursion
    limit on a degenerate 5*10^4-deep tree). Implemented below as
    `max_product_iterative`.
"""

from typing import List, Optional

MOD = 10**9 + 7


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None):
        self.val = val
        self.left = left
        self.right = right


def max_product(root: Optional[TreeNode]) -> int:
    sums: List[int] = []

    def dfs(node: Optional[TreeNode]) -> int:
        if not node:
            return 0
        s = node.val + dfs(node.left) + dfs(node.right)
        sums.append(s)
        return s

    total = dfs(root)
    best = max(s * (total - s) for s in sums)
    return best % MOD


def max_product_iterative(root: Optional[TreeNode]) -> int:
    """Post-order traversal with an explicit stack; safe for very deep trees."""
    subtree = {}
    stack = [(root, False)]
    while stack:
        node, done = stack.pop()
        if node is None:
            continue
        if done:
            subtree[node] = (node.val + subtree.get(node.left, 0)
                             + subtree.get(node.right, 0))
        else:
            stack.append((node, True))
            stack.append((node.right, False))
            stack.append((node.left, False))
    total = subtree[root]
    return max(s * (total - s) for s in subtree.values()) % MOD


def build(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Build a tree from LeetCode level-order list representation."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = [root]
    i = 1
    head = 0
    while i < len(values):
        node = queue[head]
        head += 1
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


if __name__ == "__main__":
    for fn in (max_product, max_product_iterative):
        assert fn(build([1, 2, 3, 4, 5, 6])) == 110
        assert fn(build([1, None, 2, 3, 4, None, None, 5, 6])) == 90
        # Minimum size: two nodes
        assert fn(build([1, 1])) == 1
        assert fn(build([2, 3])) == 6
        # Larger values - answer must be maximised before mod
        assert fn(build([10000] * 3)) == 10000 * 20000

    # Deep degenerate chain (iterative version avoids recursion limit)
    n = 50000
    root = TreeNode(1)
    cur = root
    for _ in range(n - 1):
        cur.right = TreeNode(1)
        cur = cur.right
    assert max_product_iterative(root) == (25000 * 25000) % MOD

    print("All tests passed!")

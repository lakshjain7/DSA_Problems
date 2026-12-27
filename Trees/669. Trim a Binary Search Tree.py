"""
669. Trim a Binary Search Tree
Difficulty: Medium
Topics: Tree, Depth-First Search, Binary Search Tree, Binary Tree

Problem:
Given the root of a binary search tree and two bounds low and high, trim the
tree so that every remaining value lies in [low, high]. Trimming must not change
the relative structure of the nodes that stay: if a node was a descendant of
another kept node, it must still be its descendant. The answer is unique.
Return the root of the trimmed tree (it may differ from the original root).

Example 1:
    Input:  root = [1,0,2], low = 1, high = 2
    Output: [1,null,2]

Example 2:
    Input:  root = [3,0,4,null,2,null,null,1], low = 1, high = 3
    Output: [3,2,null,1]

Constraints:
    - The number of nodes is in the range [1, 10^4]
    - 0 <= Node.val <= 10^4
    - Node values are unique
    - root is a valid binary search tree
    - 0 <= low <= high <= 10^4

Approach (recursion using the BST property):
    - node.val < low:  the node and its whole left subtree are too small, so the
      answer for this subtree is the trimmed right subtree.
    - node.val > high: symmetric, the answer is the trimmed left subtree.
    - otherwise: the node stays; trim both children and reattach the results.
    A discarded node is replaced by a subtree that was already below it, so
    ancestor/descendant relations between the kept nodes never change.

    Time:  O(n), each node is visited at most once
    Space: O(h) recursion stack, where h is the tree height

Alternative (iterative):
    Move the root into range, then walk down each boundary. On the left side,
    splice out children smaller than low by linking to their right child; on the
    right side, splice out children larger than high by linking to their left
    child.

    Time:  O(h), only one path per boundary is followed
    Space: O(1)
"""

from collections import deque
from typing import List, Optional


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: "Optional[TreeNode]" = None,
        right: "Optional[TreeNode]" = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def trim_bst(root: Optional[TreeNode], low: int, high: int) -> Optional[TreeNode]:
    """Recursive solution."""
    if root is None:
        return None
    if root.val < low:
        return trim_bst(root.right, low, high)
    if root.val > high:
        return trim_bst(root.left, low, high)
    root.left = trim_bst(root.left, low, high)
    root.right = trim_bst(root.right, low, high)
    return root


def trim_bst_iterative(
    root: Optional[TreeNode], low: int, high: int
) -> Optional[TreeNode]:
    """Iterative O(1)-space solution."""
    while root and not low <= root.val <= high:
        root = root.right if root.val < low else root.left

    node = root
    while node:
        while node.left and node.left.val < low:
            node.left = node.left.right
        node = node.left

    node = root
    while node:
        while node.right and node.right.val > high:
            node.right = node.right.left
        node = node.right

    return root


def build(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Build a tree from LeetCode level-order format."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def to_list(root: Optional[TreeNode]) -> List[Optional[int]]:
    """Convert a tree to LeetCode level-order format."""
    result: List[Optional[int]] = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            result.append(None)
            continue
        result.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while result and result[-1] is None:
        result.pop()
    return result


if __name__ == "__main__":
    cases = [
        ([1, 0, 2], 1, 2, [1, None, 2]),
        ([3, 0, 4, None, 2, None, None, 1], 1, 3, [3, 2, None, 1]),
        ([1], 1, 1, [1]),                            # single node kept
        ([1], 2, 3, []),                             # everything removed
        ([5, 3, 8, 2, 4, 7, 9], 0, 10, [5, 3, 8, 2, 4, 7, 9]),  # unchanged
        ([5, 3, 8, 2, 4, 7, 9], 7, 8, [8, 7]),       # root too small
        ([5, 3, 8, 2, 4, 7, 9], 2, 3, [3, 2]),       # root too large
        ([5, 3, 8, 2, 4, 7, 9], 4, 7, [5, 4, 7]),    # both sides trimmed
        ([1, None, 2, None, 3, None, 4], 3, 4, [3, None, 4]),   # skewed
    ]
    for solve in (trim_bst, trim_bst_iterative):
        for values, low, high, expected in cases:
            # Rebuild every time because both solutions modify the tree.
            assert to_list(solve(build(values), low, high)) == expected

    print("All tests passed!")

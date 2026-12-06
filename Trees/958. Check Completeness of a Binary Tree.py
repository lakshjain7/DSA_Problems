"""
958. Check Completeness of a Binary Tree
Difficulty: Medium
Topics: Tree, Breadth-First Search, Binary Tree

Problem:
Given the root of a binary tree, determine if it is a complete binary tree.
In a complete binary tree, every level, except possibly the last, is
completely filled, and all nodes in the last level are as far left as
possible. It can have between 1 and 2^h nodes inclusive at the last level h.

Example 1:
    Input: root = [1,2,3,4,5,6]
    Output: true
    Explanation: Every level before the last is full (levels with node-values
    {1} and {2, 3}), and all nodes in the last level ({4, 5, 6}) are as far
    left as possible.

Example 2:
    Input: root = [1,2,3,4,5,null,7]
    Output: false
    Explanation: The node with value 7 isn't as far left as possible.

Constraints:
    The number of nodes in the tree is in the range [1, 100].
    1 <= Node.val <= 1000

Approach (BFS, "no node after the first gap"):
    Do a level-order traversal that also enqueues None children. In a
    complete tree, the BFS order lists all real nodes first and then only
    Nones — i.e. once we see the first None, every later entry must also be
    None. If we ever pop a real node after having seen a None, there is a
    gap to the left of that node (or a missing node on an earlier level),
    so the tree is not complete.

Complexity:
    Time:  O(n) — every node (and at most n+1 None placeholders) visited once.
    Space: O(w) — queue holds at most one level plus its children.

Alternative (index numbering / DFS):
    Number nodes like a heap: root = 1, left = 2i, right = 2i+1. The tree is
    complete iff the largest index equals the node count. Count nodes and
    track the max index with DFS. Time O(n), Space O(h).
"""
from collections import deque
from typing import List, Optional


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None):
        self.val = val
        self.left = left
        self.right = right


def is_complete_tree(root: Optional[TreeNode]) -> bool:
    q = deque([root])
    seen_gap = False
    while q:
        node = q.popleft()
        if node is None:
            seen_gap = True
            continue
        if seen_gap:
            return False
        q.append(node.left)
        q.append(node.right)
    return True


def is_complete_tree_index(root: Optional[TreeNode]) -> bool:
    if root is None:
        return True
    count = 0
    max_idx = 0
    stack = [(root, 1)]
    while stack:
        node, idx = stack.pop()
        count += 1
        max_idx = max(max_idx, idx)
        if node.left:
            stack.append((node.left, 2 * idx))
        if node.right:
            stack.append((node.right, 2 * idx + 1))
    return max_idx == count


def build(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Build a tree from LeetCode-style level-order list."""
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
        ([1, 2, 3, 4, 5, 6], True),
        ([1, 2, 3, 4, 5, None, 7], False),
        ([1], True),
        ([1, 2], True),
        ([1, None, 2], False),
        ([1, 2, 3, None, 4], False),
        ([1, 2, 3, 4, 5, 6, 7], True),
        ([1, 2, 3, 4], True),
        ([1, 2, 3, 4, None, 5], False),
        ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], True),
        ([1, 2, None, 3], False),
    ]
    for f in (is_complete_tree, is_complete_tree_index):
        for vals, exp in cases:
            assert f(build(vals)) == exp, (f.__name__, vals, exp)

    # Deep left-only chain of 100 nodes: definitely not complete
    root = cur = TreeNode(1)
    for v in range(2, 101):
        cur.left = TreeNode(v)
        cur = cur.left
    assert is_complete_tree(root) is False
    assert is_complete_tree_index(root) is False

    # Complete tree with exactly 100 nodes
    full = build(list(range(1, 101)))
    assert is_complete_tree(full) is True
    assert is_complete_tree_index(full) is True

    print("All tests passed for 958. Check Completeness of a Binary Tree")

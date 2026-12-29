"""
99. Recover Binary Search Tree
Difficulty: Medium
Topics: Tree, Depth-First Search, Binary Search Tree, Morris Traversal

Problem
-------
You are given the root of a binary search tree in which the values of exactly
two nodes were swapped by mistake. Recover the tree in place, without changing
its structure.

Example 1:
    Input:  root = [1,3,null,null,2]
    Output: [3,1,null,null,2]
    Explanation: 3 cannot be a left child of 1. Swapping 1 and 3 fixes the BST.

Example 2:
    Input:  root = [3,1,4,null,null,2]
    Output: [2,1,4,null,null,3]
    Explanation: 2 cannot be in the right subtree of 3. Swapping 2 and 3 fixes it.

Constraints:
    - The number of nodes is in the range [2, 1000].
    - -2^31 <= Node.val <= 2^31 - 1

Follow up: an O(n) space solution is straightforward. Can you use O(1) space?

Approach (Morris inorder traversal)
-----------------------------------
The inorder traversal of a valid BST is strictly increasing. Swapping two
values creates "inversions", places where prev.val > curr.val:
    - Adjacent values swapped     -> one inversion,  e.g. 1 [3 2] 4
    - Non-adjacent values swapped -> two inversions, e.g. 1 [5 3] [4 2] 6
In both cases the misplaced nodes are the LARGER node of the first inversion
and the SMALLER node of the last inversion, so we record those and swap them.

Morris traversal gives inorder in O(1) space: before entering a left subtree,
thread its rightmost node (the inorder predecessor) back to the current node.
Following that thread later tells us the left subtree is done, and we remove
the thread. The loop must run to completion, with no early exit, so that every
thread is removed and the original structure is restored.

Complexity
----------
Morris:    Time O(n) (each edge is walked a constant number of times), Space O(1)
Iterative: Time O(n), Space O(h), where h is the tree height
"""

from typing import List, Optional


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: "Optional[TreeNode]" = None,
        right: "Optional[TreeNode]" = None,
    ):
        self.val = val
        self.left = left
        self.right = right


def recover_tree(root: Optional[TreeNode]) -> None:
    """Morris traversal: O(n) time, O(1) extra space. Modifies root in place."""
    first = second = prev = None
    curr = root

    while curr:
        if curr.left:
            pred = curr.left
            while pred.right and pred.right is not curr:
                pred = pred.right
            if pred.right is None:
                pred.right = curr  # create the thread, then go left
                curr = curr.left
                continue
            pred.right = None  # left subtree finished: remove the thread

        # Visit curr in inorder position.
        if prev and prev.val > curr.val:
            if first is None:
                first = prev
            second = curr
        prev = curr
        curr = curr.right

    if first and second:
        first.val, second.val = second.val, first.val


def recover_tree_stack(root: Optional[TreeNode]) -> None:
    """Alternative: iterative inorder with an explicit stack, O(h) space."""
    first = second = prev = None
    stack: List[TreeNode] = []
    curr = root

    while stack or curr:
        while curr:
            stack.append(curr)
            curr = curr.left
        curr = stack.pop()
        if prev and prev.val > curr.val:
            if first is None:
                first = prev
            second = curr
        prev = curr
        curr = curr.right

    if first and second:
        first.val, second.val = second.val, first.val


if __name__ == "__main__":
    from itertools import combinations

    def build(values: List[Optional[int]]) -> Optional[TreeNode]:
        """Build a tree from LeetCode level-order format."""
        if not values:
            return None
        root = TreeNode(values[0])
        queue, i = [root], 1
        for node in queue:
            for side in ("left", "right"):
                if i < len(values):
                    if values[i] is not None:
                        child = TreeNode(values[i])
                        setattr(node, side, child)
                        queue.append(child)
                    i += 1
        return root

    def serialize(root: Optional[TreeNode]) -> List[Optional[int]]:
        out: List[Optional[int]] = []
        queue = [root]
        for node in queue:
            out.append(node.val if node else None)
            if node:
                queue.extend((node.left, node.right))
        while out and out[-1] is None:
            out.pop()
        return out

    cases = [
        ([1, 3, None, None, 2], [3, 1, None, None, 2]),
        ([3, 1, 4, None, None, 2], [2, 1, 4, None, None, 3]),
        ([1, 2], [2, 1]),  # two nodes, left child
        ([2, None, 1], [1, None, 2]),  # two nodes, right child
        ([-5, 0, 7], [0, -5, 7]),  # negative values
        ([2**31 - 1, None, -(2**31)], [-(2**31), None, 2**31 - 1]),  # limits
    ]
    for solve in (recover_tree, recover_tree_stack):
        for values, expected in cases:
            tree = build(values)
            solve(tree)
            assert serialize(tree) == expected, (solve.__name__, values)

        # Every possible swap in a 7-node BST must be repaired.
        valid = [4, 2, 6, 1, 3, 5, 7]
        for i, j in combinations(range(len(valid)), 2):
            broken = valid[:]
            broken[i], broken[j] = broken[j], broken[i]
            tree = build(broken)
            solve(tree)
            assert serialize(tree) == valid, (solve.__name__, broken)

    print("All tests passed!")

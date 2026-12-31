"""
1382. Balance a Binary Search Tree
Difficulty: Medium
Topics: Tree, Binary Search Tree, Depth-First Search, Divide and Conquer, Greedy

Problem:
Given the root of a binary search tree, return a balanced binary search tree
with the same node values. If there is more than one answer, return any of
them. A binary search tree is balanced if the depth of the two subtrees of
every node never differs by more than 1.

Example 1:
    Input: root = [1,null,2,null,3,null,4]
    Output: [2,1,3,null,null,null,4]
    Explanation: [3,1,4,null,2] is also accepted.

Example 2:
    Input: root = [2,1,3]
    Output: [2,1,3]

Constraints:
    The number of nodes in the tree is in the range [1, 10^4].
    1 <= Node.val <= 10^5

Approach (inorder traversal + rebuild from the middle):
An inorder walk of a BST yields its nodes in sorted order. Making the middle
node the root leaves two halves whose sizes differ by at most 1; recursing on
each half does the same at every level. The height of a tree built this way
depends only on its size and never decreases as size grows. Sizes differing by
1 therefore give heights differing by at most 1, so every node is balanced.
The walk is iterative because a skewed input can be 10^4 levels deep, which
would exceed Python's default recursion limit. The rebuild only recurses
O(log n) deep.

Complexity:
    Time:  O(n)
    Space: O(n) for the sorted node list

Alternative (Day-Stout-Warren, in place):
Right-rotate the tree into a sorted right-leaning "vine", then repeatedly
left-rotate every other vine node to halve its length. The first round only
handles the nodes that overflow the largest perfect tree.
    Time: O(n), Space: O(1)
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


def inorder_nodes(root: Optional[TreeNode]) -> List[TreeNode]:
    nodes: List[TreeNode] = []
    stack: List[TreeNode] = []
    node = root
    while node or stack:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        nodes.append(node)
        node = node.right
    return nodes


def balance_bst(root: Optional[TreeNode]) -> Optional[TreeNode]:
    nodes = inorder_nodes(root)

    def build(lo: int, hi: int) -> Optional[TreeNode]:
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        node = nodes[mid]
        node.left = build(lo, mid - 1)
        node.right = build(mid + 1, hi)
        return node

    return build(0, len(nodes) - 1)


def balance_bst_dsw(root: Optional[TreeNode]) -> Optional[TreeNode]:
    dummy = TreeNode(0, None, root)

    # Phase 1: flatten into a right-leaning vine and count the nodes.
    size = 0
    tail = dummy
    while tail.right:
        node = tail.right
        if node.left:
            child = node.left
            node.left = child.right
            child.right = node
            tail.right = child
        else:
            size += 1
            tail = node

    def compress(rotations: int) -> None:
        parent = dummy
        for _ in range(rotations):
            node = parent.right
            child = node.right
            node.right = child.left
            child.left = node
            parent.right = child
            parent = child

    # Phase 2: compress the vine; perfect = largest 2^h - 1 that is <= size.
    perfect = (1 << ((size + 1).bit_length() - 1)) - 1
    compress(size - perfect)
    while perfect > 1:
        perfect //= 2
        compress(perfect)
    return dummy.right


if __name__ == "__main__":
    import random

    def insert(root: Optional[TreeNode], val: int) -> TreeNode:
        if root is None:
            return TreeNode(val)
        node = root
        while True:
            if val < node.val:
                if node.left is None:
                    node.left = TreeNode(val)
                    return root
                node = node.left
            else:
                if node.right is None:
                    node.right = TreeNode(val)
                    return root
                node = node.right

    def make(values: List[int]) -> Optional[TreeNode]:
        root = None
        for v in values:
            root = insert(root, v)
        return root

    def height(node: Optional[TreeNode]) -> int:
        """Height of the tree; fails if any node is unbalanced."""
        if node is None:
            return 0
        lh, rh = height(node.left), height(node.right)
        assert abs(lh - rh) <= 1, f"unbalanced at {node.val}"
        return 1 + max(lh, rh)

    rng = random.Random(1382)
    cases = [[1, 2, 3, 4], [2, 1, 3], [7], [5, 4, 3, 2, 1], [1, 5, 2, 4, 3]]
    cases += [list(range(n)) for n in range(1, 65)]
    cases += [rng.sample(range(1000), rng.randint(1, 200)) for _ in range(50)]

    for solve in (balance_bst, balance_bst_dsw):
        assert solve(None) is None
        for values in cases:
            result = solve(make(values))
            assert [n.val for n in inorder_nodes(result)] == sorted(values)
            height(result)

        # Fully skewed tree at the maximum size: must not hit the recursion limit.
        root = None
        for v in range(10_000, 0, -1):
            root = TreeNode(v, None, root)
        result = solve(root)
        assert height(result) == 14
        assert [n.val for n in inorder_nodes(result)] == list(range(1, 10_001))

    print("All tests passed!")

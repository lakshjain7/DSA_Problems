"""
889. Construct Binary Tree from Preorder and Postorder Traversal
Difficulty: Medium
Topics: Array, Hash Table, Divide and Conquer, Tree, Binary Tree

Problem:
Given two integer arrays, `preorder` and `postorder` where `preorder` is the
preorder traversal of a binary tree of distinct values and `postorder` is the
postorder traversal of the same tree, reconstruct and return the binary tree.

If there exist multiple answers, you can return any of them.

Example 1:
    Input: preorder = [1,2,4,5,3,6,7], postorder = [4,5,2,6,7,3,1]
    Output: [1,2,3,4,5,6,7]

Example 2:
    Input: preorder = [1], postorder = [1]
    Output: [1]

Constraints:
    1 <= preorder.length <= 30
    1 <= preorder[i] <= preorder.length
    All the values of preorder are unique.
    postorder.length == preorder.length
    1 <= postorder[i] <= postorder.length
    All the values of postorder are unique.
    It is guaranteed that preorder and postorder are the preorder traversal
    and postorder traversal of the same binary tree.

Approach (recursive divide & conquer with index map):
    preorder  = [root, (left subtree...), (right subtree...)]
    postorder = [(left subtree...), (right subtree...), root]

    If the current segment has more than one node, preorder[pre_l + 1] is the
    root of the LEFT subtree (we choose to treat it as left when a node has a
    single child -- that ambiguity is why "any answer" is accepted). Its
    position in postorder marks the END of the left subtree there, which tells
    us the left subtree size L = pos - post_l + 1. Recurse on:
        left : pre[pre_l+1 .. pre_l+L],      post[post_l .. post_l+L-1]
        right: pre[pre_l+L+1 .. pre_r],      post[post_l+L .. post_r-1]
    A hash map value -> postorder index makes each lookup O(1).

Complexity:
    Time:  O(n)  -- each node is created once with an O(1) lookup.
    Space: O(n)  -- index map + recursion depth (O(h), up to n for a skewed tree).

Alternative (iterative with stack, O(n)):
    Walk preorder, pushing each new node as the left child if the stack top
    has no left child, else as the right child. Whenever the stack top equals
    postorder[j], that subtree is complete: pop it and advance j.
"""

from typing import List, Optional
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None):
        self.val = val
        self.left = left
        self.right = right


class Solution:
    def constructFromPrePost(self, preorder: List[int],
                             postorder: List[int]) -> Optional[TreeNode]:
        post_idx = {v: i for i, v in enumerate(postorder)}

        def build(pre_l: int, pre_r: int, post_l: int) -> Optional[TreeNode]:
            if pre_l > pre_r:
                return None
            root = TreeNode(preorder[pre_l])
            if pre_l == pre_r:
                return root
            left_root = preorder[pre_l + 1]
            left_size = post_idx[left_root] - post_l + 1
            root.left = build(pre_l + 1, pre_l + left_size, post_l)
            root.right = build(pre_l + left_size + 1, pre_r, post_l + left_size)
            return root

        return build(0, len(preorder) - 1, 0)

    def constructFromPrePostIterative(self, preorder: List[int],
                                      postorder: List[int]) -> Optional[TreeNode]:
        stack: List[TreeNode] = []
        j = 0
        root = None
        for v in preorder:
            node = TreeNode(v)
            if not stack:
                root = node
            elif stack[-1].left is None:
                stack[-1].left = node
            else:
                stack[-1].right = node
            stack.append(node)
            while stack and j < len(postorder) and stack[-1].val == postorder[j]:
                stack.pop()
                j += 1
        return root


# ---------- helpers for testing ----------
def preorder_of(root: Optional[TreeNode]) -> List[int]:
    return [] if not root else [root.val] + preorder_of(root.left) + preorder_of(root.right)


def postorder_of(root: Optional[TreeNode]) -> List[int]:
    return [] if not root else postorder_of(root.left) + postorder_of(root.right) + [root.val]


def level_order(root: Optional[TreeNode]) -> List[Optional[int]]:
    out: List[Optional[int]] = []
    q = deque([root])
    while q:
        n = q.popleft()
        if n:
            out.append(n.val)
            q.append(n.left)
            q.append(n.right)
        else:
            out.append(None)
    while out and out[-1] is None:
        out.pop()
    return out


if __name__ == "__main__":
    s = Solution()
    cases = [
        ([1, 2, 4, 5, 3, 6, 7], [4, 5, 2, 6, 7, 3, 1]),
        ([1], [1]),
        ([1, 2], [2, 1]),
        ([1, 2, 3], [3, 2, 1]),                 # chain
        ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]),     # deep chain
        ([3, 9, 20, 15, 7], [9, 15, 7, 20, 3]),
    ]
    for pre, post in cases:
        for fn in (s.constructFromPrePost, s.constructFromPrePostIterative):
            t = fn(pre, post)
            assert preorder_of(t) == pre, (fn.__name__, pre)
            assert postorder_of(t) == post, (fn.__name__, post)

    assert level_order(s.constructFromPrePost([1, 2, 4, 5, 3, 6, 7],
                                              [4, 5, 2, 6, 7, 3, 1])) == [1, 2, 3, 4, 5, 6, 7]
    assert level_order(s.constructFromPrePostIterative([1, 2, 4, 5, 3, 6, 7],
                                                       [4, 5, 2, 6, 7, 3, 1])) == [1, 2, 3, 4, 5, 6, 7]
    print("All tests passed!")

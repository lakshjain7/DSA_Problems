"""
117. Populating Next Right Pointers in Each Node II
Difficulty: Medium
Topics: Linked List, Tree, Depth-First Search, Breadth-First Search, Binary Tree

Problem:
Given a binary tree

    struct Node {
      int val;
      Node *left;
      Node *right;
      Node *next;
    }

Populate each next pointer to point to its next right node. If there is no
next right node, the next pointer should be set to NULL.

Initially, all next pointers are set to NULL.

Unlike problem 116, the tree is NOT guaranteed to be perfect.

Example 1:
    Input: root = [1,2,3,4,5,null,7]
    Output: [1,#,2,3,#,4,5,7,#]
    Explanation: Each next pointer points to its next right node; '#' marks
    the end of each level in the serialized output.

Example 2:
    Input: root = []
    Output: []

Constraints:
    The number of nodes in the tree is in the range [0, 6000].
    -100 <= Node.val <= 100

Follow-up:
    You may only use constant extra space. The recursive approach is fine;
    implicit stack space does not count as extra space.

Approach (O(1) space: walk the current level as a linked list):
    Once a level's next pointers are set, that level IS a linked list. Walk it
    left-to-right and stitch together the children of every node into the next
    level's linked list, using a dummy head and a `tail` pointer:

        for node in current level (via .next):
            if node.left:  tail.next = node.left;  tail = tail.next
            if node.right: tail.next = node.right; tail = tail.next
        current level = dummy.next

    Why it works: the children of a level, read left to right across all its
    nodes, are exactly the next level in left-to-right order. Appending them to
    a running tail links each child to its right neighbor — even across parents
    and across gaps created by missing children. The dummy node avoids special-
    casing "first child of the level".

Complexity:
    Time:  O(n) - every node is visited once as parent and once as child.
    Space: O(1) - only a few pointers (the dummy node is reused per level).
"""
from collections import deque
from typing import List, Optional


class Node:
    def __init__(self, val: int = 0, left: "Node" = None, right: "Node" = None,
                 next: "Node" = None):
        self.val = val
        self.left = left
        self.right = right
        self.next = next


class Solution:
    def connect(self, root: Optional[Node]) -> Optional[Node]:
        level = root
        dummy = Node(0)
        while level:
            dummy.next = None
            tail = dummy
            node = level
            while node:
                if node.left:
                    tail.next = node.left
                    tail = tail.next
                if node.right:
                    tail.next = node.right
                    tail = tail.next
                node = node.next
            level = dummy.next
        return root


class SolutionBFS:
    """
    Alternative: level-order BFS with a queue. Link each popped node to the
    next node in the same level. Simpler, but O(w) extra space (w = max width).
    """

    def connect(self, root: Optional[Node]) -> Optional[Node]:
        if not root:
            return None
        q = deque([root])
        while q:
            prev = None
            for _ in range(len(q)):
                node = q.popleft()
                if prev:
                    prev.next = node
                prev = node
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
        return root


# ---------- helpers ----------
def build(values: List[Optional[int]]) -> Optional[Node]:
    if not values or values[0] is None:
        return None
    root = Node(values[0])
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node.left = Node(values[i])
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = Node(values[i])
            q.append(node.right)
        i += 1
    return root


def serialize(root: Optional[Node]) -> List:
    """Serialize via next pointers: leftmost node of each level, then walk .next."""
    out: List = []
    leftmost = root
    while leftmost:
        node = leftmost
        while node:
            out.append(node.val)
            node = node.next
        out.append("#")
        # find first node of next level (scan level for first child)
        node = leftmost
        nxt_leftmost = None
        while node and not nxt_leftmost:
            nxt_leftmost = node.left or node.right
            node = node.next
        leftmost = nxt_leftmost
    return out


if __name__ == "__main__":
    for Sol in (Solution, SolutionBFS):
        sol = Sol()
        assert serialize(sol.connect(build([1, 2, 3, 4, 5, None, 7]))) == \
            [1, "#", 2, 3, "#", 4, 5, 7, "#"]
        assert serialize(sol.connect(build([]))) == []
        assert serialize(sol.connect(build([1]))) == [1, "#"]
        # gap across parents: 4 (left of 2) must link to 7 (right of 3)
        assert serialize(sol.connect(build([1, 2, 3, 4, None, None, 7]))) == \
            [1, "#", 2, 3, "#", 4, 7, "#"]
        # skewed left chain
        assert serialize(sol.connect(build([1, 2, None, 3, None, 4]))) == \
            [1, "#", 2, "#", 3, "#", 4, "#"]
        # deeper level whose first child sits under a later parent
        r = sol.connect(build([1, 2, 3, None, None, 6, 7, 8, None, None, 9]))
        assert serialize(r) == [1, "#", 2, 3, "#", 6, 7, "#", 8, 9, "#"]
        # rightmost nodes have next == None
        r = sol.connect(build([1, 2, 3, 4, 5, 6, 7]))
        assert r.next is None and r.right.next is None and r.right.right.next is None
        assert r.left.right.next is r.right.left

    print("All tests passed!")

"""
1530. Number of Good Leaf Nodes Pairs
Difficulty: Medium
Topics: Tree, Depth-First Search, Binary Tree

Problem
-------
Given the root of a binary tree and an integer distance, call a pair of two
different leaf nodes good if the shortest path between them has length (number
of edges) less than or equal to distance. Return the number of good leaf pairs.

Example 1:
    Input:  root = [1,2,3,null,4], distance = 3
    Output: 1
    Explanation: the leaves are 3 and 4, and the path between them has length 3.

Example 2:
    Input:  root = [1,2,3,4,5,6,7], distance = 3
    Output: 2
    Explanation: the good pairs are [4,5] and [6,7], each at distance 2.
    The pair [4,6] is not good because its path has length 4.

Example 3:
    Input:  root = [7,1,4,6,null,5,3,null,null,null,null,null,2], distance = 3
    Output: 1
    Explanation: the only good pair is [2,5].

Constraints
-----------
    * The number of nodes in the tree is in the range [1, 2^10].
    * 1 <= Node.val <= 100
    * 1 <= distance <= 10

Approach: post-order DFS with distance buckets
----------------------------------------------
The path between two leaves bends at exactly one node: their lowest common
ancestor (LCA). So each pair can be counted once, at its LCA.

For every node return a list counts, where counts[d] is the number of leaves in
its subtree that are d edges below it (only d <= distance matters):
    * A leaf returns counts[0] = 1.
    * At an internal node, a leaf at depth a below the left child and one at
      depth b below the right child are a + b + 2 edges apart. Add
      left[a] * right[b] whenever a + b + 2 <= distance.
    * Every leaf is one edge further from the parent, so the node's own list is
      the sum of its children's lists shifted right by one.

Complexity
----------
Let n be the number of nodes, D = distance and h the tree height.
    Time:  O(n * D^2), at most D^2 bucket pairs per node.
    Space: O(h * D) for the lists alive on the recursion stack.
"""

from collections import defaultdict, deque
from typing import Dict, List, Optional


class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: Optional["TreeNode"] = None,
        right: Optional["TreeNode"] = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def count_pairs(root: Optional[TreeNode], distance: int) -> int:
    """Post-order DFS that counts each leaf pair at its LCA."""
    good_pairs = 0

    def dfs(node: Optional[TreeNode]) -> List[int]:
        nonlocal good_pairs
        counts = [0] * (distance + 1)
        if node is None:
            return counts
        if node.left is None and node.right is None:
            counts[0] = 1
            return counts

        left = dfs(node.left)
        right = dfs(node.right)

        for a in range(distance - 1):
            if left[a]:
                for b in range(distance - 1 - a):  # a + b + 2 <= distance
                    good_pairs += left[a] * right[b]

        for d in range(distance):
            counts[d + 1] = left[d] + right[d]
        return counts

    dfs(root)
    return good_pairs


def count_pairs_bfs(root: Optional[TreeNode], distance: int) -> int:
    """
    Alternative: treat the tree as an undirected graph and run a BFS of depth
    `distance` from every leaf. Each pair is found from both ends, so halve it.
    Time O(L * n) for L leaves, space O(n).
    """
    if root is None:
        return 0

    graph: Dict[TreeNode, List[TreeNode]] = defaultdict(list)
    leaves = set()
    stack = [root]
    while stack:
        node = stack.pop()
        if node.left is None and node.right is None:
            leaves.add(node)
        for child in (node.left, node.right):
            if child is not None:
                graph[node].append(child)
                graph[child].append(node)
                stack.append(child)

    found = 0
    for leaf in leaves:
        seen = {leaf}
        queue = deque([(leaf, 0)])
        while queue:
            node, dist = queue.popleft()
            if node is not leaf and node in leaves:
                found += 1
            if dist == distance:
                continue
            for neighbour in graph[node]:
                if neighbour not in seen:
                    seen.add(neighbour)
                    queue.append((neighbour, dist + 1))
    return found // 2


def build_tree(values: List[Optional[int]]) -> Optional[TreeNode]:
    """Build a tree from LeetCode's level-order list format."""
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
        if i < len(values):
            if values[i] is not None:
                node.right = TreeNode(values[i])
                queue.append(node.right)
            i += 1
    return root


if __name__ == "__main__":
    import random

    cases = [
        ([1, 2, 3, None, 4], 3, 1),
        ([1, 2, 3, 4, 5, 6, 7], 3, 2),
        ([7, 1, 4, 6, None, 5, 3, None, None, None, None, None, 2], 3, 1),
        ([100], 1, 0),                      # a single leaf has no partner
        ([1, 1, 1], 2, 1),                  # siblings are 2 edges apart
        ([1, 1, 1], 1, 0),                  # two leaves are never 1 apart
        ([1, 2, 3, 4, 5, 6, 7], 4, 6),      # every pair of 4 leaves
        ([1, 2, None, 3, None, 4], 10, 0),  # a chain has only one leaf
    ]
    for solve in (count_pairs, count_pairs_bfs):
        for values, distance, expected in cases:
            assert solve(build_tree(values), distance) == expected, (
                solve.__name__,
                values,
            )

    # Random trees: both approaches must agree.
    rng = random.Random(1530)
    for _ in range(300):
        root = TreeNode(1)
        nodes = [root]
        for _ in range(rng.randint(0, 25)):
            parent = rng.choice(nodes)
            side = rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                child = TreeNode(1)
                setattr(parent, side, child)
                nodes.append(child)
        distance = rng.randint(1, 10)
        assert count_pairs(root, distance) == count_pairs_bfs(root, distance)

    print("All tests passed!")

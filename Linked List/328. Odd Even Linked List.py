"""
328. Odd Even Linked List
Difficulty: Medium
Topics: Linked List

Problem:
Given the head of a singly linked list, group all the nodes with odd indices
together followed by the nodes with even indices, and return the reordered
list.

The first node is considered odd, the second node even, and so on.

Note that the relative order inside both the even and odd groups should
remain as it was in the input.

You must solve the problem in O(1) extra space complexity and O(n) time
complexity.

Example 1:
    Input: head = [1,2,3,4,5]
    Output: [1,3,5,2,4]

Example 2:
    Input: head = [2,1,3,5,6,4,7]
    Output: [2,3,6,7,1,5,4]

Constraints:
    - The number of nodes in the linked list is in the range [0, 10^4].
    - -10^6 <= Node.val <= 10^6

Approach (two interleaved chains, re-linked in place):
    Keep two tails: `odd` starting at head and `even` starting at head.next,
    and remember `even_head`. In each step the node after `even` is the next
    odd node, and the node after that is the next even node:
        odd.next  = even.next ; odd  = odd.next
        even.next = odd.next  ; even = even.next
    Loop while `even` and `even.next` exist (i.e. there is another odd node
    to pull forward). Finally attach the even chain after the odd chain:
    odd.next = even_head. Only pointers are rewired, so relative order within
    each group is preserved and no extra nodes are allocated.

Complexity:
    Time:  O(n) - single pass.
    Space: O(1) - a constant number of pointers.

Alternative (two dummy heads):
    Walk the list with an index counter and append each node to either an
    odd-dummy chain or an even-dummy chain, then join them. Same O(n)/O(1),
    a bit more general (easily extends to "split by any predicate").
"""

from typing import List, Optional


class ListNode:
    def __init__(self, val: int = 0, next: "Optional[ListNode]" = None):
        self.val = val
        self.next = next


class Solution:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        odd, even = head, head.next
        even_head = even
        while even and even.next:
            odd.next = even.next
            odd = odd.next
            even.next = odd.next
            even = even.next
        odd.next = even_head
        return head


class SolutionDummy:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        odd_dummy, even_dummy = ListNode(), ListNode()
        o, e = odd_dummy, even_dummy
        idx = 1
        cur = head
        while cur:
            if idx % 2:
                o.next = cur
                o = cur
            else:
                e.next = cur
                e = cur
            cur = cur.next
            idx += 1
        e.next = None          # terminate even chain (prevents cycles)
        o.next = even_dummy.next
        return odd_dummy.next


def build(values: List[int]) -> Optional[ListNode]:
    dummy = ListNode()
    cur = dummy
    for v in values:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next


def to_list(head: Optional[ListNode]) -> List[int]:
    out = []
    seen = 0
    while head:
        out.append(head.val)
        head = head.next
        seen += 1
        assert seen <= 20000, "cycle detected"
    return out


if __name__ == "__main__":
    cases = [
        ([1, 2, 3, 4, 5], [1, 3, 5, 2, 4]),
        ([2, 1, 3, 5, 6, 4, 7], [2, 3, 6, 7, 1, 5, 4]),
        ([], []),
        ([1], [1]),
        ([1, 2], [1, 2]),
        ([1, 2, 3], [1, 3, 2]),
        ([1, 2, 3, 4], [1, 3, 2, 4]),
        ([-1, 0, -1, 0], [-1, -1, 0, 0]),
    ]
    for vals, expected in cases:
        for sol in (Solution(), SolutionDummy()):
            got = to_list(sol.oddEvenList(build(vals)))
            assert got == expected, (type(sol).__name__, vals, got, expected)

    big = list(range(10000))
    expected = big[0::2] + big[1::2]
    for sol in (Solution(), SolutionDummy()):
        assert to_list(sol.oddEvenList(build(big))) == expected

    print("All tests passed!")

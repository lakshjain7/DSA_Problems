"""
433. Minimum Genetic Mutation
Difficulty: Medium
Topics: Hash Table, String, Breadth-First Search, Graph

Problem
-------
A gene string is an 8-character string over the letters 'A', 'C', 'G', 'T'.
One mutation is a change of a single character, for example
"AACCGGTT" --> "AACCGGTA".

There is also a gene bank recording all valid gene mutations. A gene must be
in the bank to be a valid gene string.

Given startGene, endGene and bank, return the minimum number of mutations
needed to mutate from startGene to endGene, or -1 if it is impossible. The
starting gene is assumed valid, so it might not be included in the bank.

Example 1:
    Input: startGene = "AACCGGTT", endGene = "AACCGGTA", bank = ["AACCGGTA"]
    Output: 1

Example 2:
    Input: startGene = "AACCGGTT", endGene = "AAACGGTA",
           bank = ["AACCGGTA","AACCGCTA","AAACGGTA"]
    Output: 2

Constraints:
    0 <= bank.length <= 10
    startGene.length == endGene.length == bank[i].length == 8
    startGene, endGene and bank[i] consist only of ['A', 'C', 'G', 'T'].

Approach (BFS on an implicit graph)
-----------------------------------
Treat each gene as a node, with an edge between genes that differ in exactly
one character. Every edge costs 1, so BFS from startGene reaches each gene by
a shortest path, and the level at which endGene appears is the answer.

Neighbours are generated rather than stored: change each of the L positions
to each of the other letters and keep results still in the bank. Removing a
gene from the set when it is enqueued doubles as the visited check.

Complexity
----------
Let B = len(bank), L = gene length (8), A = alphabet size (4).
Time:  O(B * L^2 * A), each gene produces L * A candidates costing O(L) each
Space: O(B * L) for the set and queue

Alternative (bidirectional BFS)
-------------------------------
Grow one frontier from each end, always expanding the smaller, until they
meet. The worst case is the same, but with branching factor b and distance d
it explores about 2 * b^(d/2) nodes rather than b^d.
"""

from collections import deque
from typing import Iterator, List

GENES = "ACGT"


def _neighbors(gene: str) -> Iterator[str]:
    """Yield every string that differs from gene in exactly one position."""
    for i, original in enumerate(gene):
        for letter in GENES:
            if letter != original:
                yield gene[:i] + letter + gene[i + 1:]


def min_mutation(start_gene: str, end_gene: str, bank: List[str]) -> int:
    """Level-by-level BFS from start_gene."""
    if start_gene == end_gene:
        return 0
    unvisited = set(bank)
    if end_gene not in unvisited:
        return -1
    unvisited.discard(start_gene)

    queue = deque([(start_gene, 0)])
    while queue:
        gene, steps = queue.popleft()
        for candidate in _neighbors(gene):
            if candidate in unvisited:
                if candidate == end_gene:
                    return steps + 1
                unvisited.remove(candidate)
                queue.append((candidate, steps + 1))
    return -1


def min_mutation_bidirectional(
    start_gene: str, end_gene: str, bank: List[str]
) -> int:
    """BFS from both ends, always expanding the smaller frontier."""
    if start_gene == end_gene:
        return 0
    unvisited = set(bank)
    if end_gene not in unvisited:
        return -1
    unvisited -= {start_gene, end_gene}

    front, back = {start_gene}, {end_gene}
    steps = 0
    while front and back:
        if len(front) > len(back):
            front, back = back, front
        steps += 1
        next_front = set()
        for gene in front:
            for candidate in _neighbors(gene):
                if candidate in back:
                    return steps
                if candidate in unvisited:
                    unvisited.remove(candidate)
                    next_front.add(candidate)
        front = next_front
    return -1


if __name__ == "__main__":
    cases = [
        ("AACCGGTT", "AACCGGTA", ["AACCGGTA"], 1),
        ("AACCGGTT", "AAACGGTA", ["AACCGGTA", "AACCGCTA", "AAACGGTA"], 2),
        ("AAAAACCC", "AACCCCCC", ["AAAACCCC", "AAACCCCC", "AACCCCCC"], 3),
        ("AACCGGTT", "AACCGGTA", [], -1),             # empty bank
        ("AACCGGTT", "AACCGGTA", ["AACCGGTC"], -1),   # end not in bank
        ("AAAAAAAA", "CCAAAAAA", ["CCAAAAAA"], -1),   # no intermediate gene
        ("AACCGGTT", "AACCGGTT", [], 0),              # already there
        # start gene also listed in the bank
        ("AACCGGTT", "AACCGGTA", ["AACCGGTT", "AACCGGTA"], 1),
        # a longer detour exists, but the two-step route must win
        (
            "AAAAAAAA",
            "CCAAAAAA",
            ["GAAAAAAA", "GCAAAAAA", "CAAAAAAA", "CCAAAAAA"],
            2,
        ),
    ]
    for solve in (min_mutation, min_mutation_bidirectional):
        for start, end, bank, expected in cases:
            original = bank[:]
            assert solve(start, end, bank) == expected, (solve.__name__, start, end)
            assert bank == original  # input must not be modified

    print("All tests passed for 433. Minimum Genetic Mutation")

"""
2402. Meeting Rooms III
Difficulty: Hard
Topics: Array, Hash Table, Sorting, Heap (Priority Queue), Simulation

Problem:
You are given an integer n. There are n rooms numbered from 0 to n - 1.

You are given a 2D integer array meetings where meetings[i] = [start_i, end_i]
means that a meeting will be held during the half-closed time interval
[start_i, end_i). All the values of start_i are unique.

Meetings are allocated to rooms in the following manner:
    1. Each meeting will take place in the unused room with the lowest number.
    2. If there are no available rooms, the meeting will be delayed until a
       room becomes free. The delayed meeting should have the same duration as
       the original meeting.
    3. When a room becomes unused, meetings that have an earlier original
       start time should be given the room.

Return the number of the room that held the most meetings. If there are
multiple rooms, return the room with the lowest number.

Example 1:
    Input: n = 2, meetings = [[0,10],[1,5],[2,7],[3,4]]
    Output: 0
    Explanation:
    - At time 0, both rooms are free. Meeting 0 starts in room 0.
    - At time 1, only room 1 is free. Meeting 1 starts in room 1.
    - At time 2, both rooms are busy. Meeting 2 is delayed.
    - At time 3, both rooms are busy. Meeting 3 is delayed.
    - At time 5, room 1 frees. Meeting 2 starts in room 1 for [5,10).
    - At time 10, both rooms free. Meeting 3 starts in room 0 for [10,11).
    Rooms 0 and 1 each held 2 meetings, so we return 0.

Example 2:
    Input: n = 3, meetings = [[1,20],[2,10],[3,5],[4,9],[6,8]]
    Output: 1
    Explanation: Room 0 held 1 meeting, rooms 1 and 2 held 2 each → 1.

Constraints:
    1 <= n <= 100
    1 <= meetings.length <= 10^5
    meetings[i].length == 2
    0 <= start_i < end_i <= 5 * 10^5
    All the values of start_i are unique.

Approach (Two heaps simulation):
    Sort meetings by start time (rule 3 then becomes "process in order").
    Maintain:
      free  — min-heap of free room ids.
      busy  — min-heap of (end_time, room_id) for occupied rooms.
    For each meeting (s, e):
      - Release every busy room whose end_time <= s back into `free`.
      - If a room is free, pop the lowest id and push (e, room) to busy.
      - Otherwise pop the earliest-ending room (ties → lowest id, which the
        tuple ordering gives us for free); the meeting is delayed to start at
        that end time, so push (end + (e - s), room).
      - Increment count[room].
    Answer is the lowest index with the maximum count.

    Why it works: meetings are handled in start order, so whenever a room
    frees up the waiting meeting with the earliest original start takes it.
    When all rooms are busy, the first room to free up is the one the delayed
    meeting must use; the (end, id) ordering resolves ties by lowest id, as
    all rooms freed at the same moment would then be "free", and the lowest
    numbered one is chosen.

Complexity:
    Time:  O(m log m + m log n) — sorting plus heap operations per meeting.
    Space: O(n) — the heaps and the counts array (plus sort space).

Alternative (Linear scan of rooms, O(m * n)):
    Keep an array room_free_at[n]. For each meeting, scan for the lowest room
    with free_at <= start; if none, pick the room with minimal free_at
    (lowest id on ties) and delay. With n <= 100 this is also acceptable and
    is a handy cross-check — implemented below as most_booked_scan.
"""
import heapq


def most_booked(n: int, meetings: list[list[int]]) -> int:
    free = list(range(n))
    heapq.heapify(free)
    busy: list[tuple[int, int]] = []  # (end_time, room)
    count = [0] * n

    for start, end in sorted(meetings):
        while busy and busy[0][0] <= start:
            _, room = heapq.heappop(busy)
            heapq.heappush(free, room)

        if free:
            room = heapq.heappop(free)
            heapq.heappush(busy, (end, room))
        else:
            free_at, room = heapq.heappop(busy)
            heapq.heappush(busy, (free_at + end - start, room))
        count[room] += 1

    best = max(count)
    return count.index(best)


def most_booked_scan(n: int, meetings: list[list[int]]) -> int:
    free_at = [0] * n
    count = [0] * n
    for start, end in sorted(meetings):
        chosen = -1
        for r in range(n):
            if free_at[r] <= start:
                chosen = r
                break
        if chosen != -1:
            free_at[chosen] = end
        else:
            chosen = min(range(n), key=lambda r: (free_at[r], r))
            free_at[chosen] += end - start
        count[chosen] += 1
    return count.index(max(count))


if __name__ == "__main__":
    import random

    for fn in (most_booked, most_booked_scan):
        assert fn(2, [[0, 10], [1, 5], [2, 7], [3, 4]]) == 0
        assert fn(3, [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]]) == 1
        assert fn(1, [[0, 1]]) == 0
        assert fn(1, [[0, 5], [1, 2], [2, 3]]) == 0
        assert fn(4, [[0, 1]]) == 0
        # rooms freeing at exactly the start time are reusable (half-open)
        assert fn(2, [[0, 2], [2, 4], [4, 6], [1, 10]]) == 0
        # unsorted input
        assert fn(2, [[3, 4], [0, 10], [2, 7], [1, 5]]) == 0
        # large delays: ends can exceed 5*10^5, no overflow issues in Python
        assert fn(2, [[0, 500000], [1, 500000], [2, 3]]) == 0

    random.seed(7)
    for _ in range(300):
        n = random.randint(1, 6)
        starts = random.sample(range(0, 60), random.randint(1, 30))
        meetings = [[s, s + random.randint(1, 15)] for s in starts]
        assert most_booked(n, meetings) == most_booked_scan(n, meetings)
    print("All tests passed!")

"""
636. Exclusive Time of Functions
Difficulty: Medium
Topics: Array, Stack

Problem:
On a single-threaded CPU, we execute a program containing n functions. Each
function has a unique ID between 0 and n-1.

Function calls are stored in a call stack: when a function call starts, its ID
is pushed onto the stack, and when a function call ends, its ID is popped off
the stack. The function whose ID is at the top of the stack is the current
function being executed. Each time a function starts or ends, we write a log
with the ID, whether it started or ended, and the timestamp.

You are given a list `logs`, where logs[i] represents the i-th log message
formatted as a string "{function_id}:{"start" | "end"}:{timestamp}". For
example, "0:start:3" means a function call with function ID 0 started at the
beginning of timestamp 3, and "1:end:2" means a function call with function
ID 1 ended at the end of timestamp 2. Note that a function can be called
multiple times, possibly recursively.

A function's exclusive time is the sum of execution times for all function
calls in the program. For example, if a function is called twice, one call
executing for 2 time units and another call executing for 1 time unit, the
exclusive time is 2 + 1 = 3.

Return the exclusive time of each function in an array, where the value at
the i-th index represents the exclusive time for the function with ID i.

Example 1:
    Input: n = 2, logs = ["0:start:0","1:start:2","1:end:5","0:end:6"]
    Output: [3,4]

Example 2:
    Input: n = 1, logs = ["0:start:0","0:start:2","0:end:5","0:start:6",
                          "0:end:6","0:end:7"]
    Output: [8]

Example 3:
    Input: n = 2, logs = ["0:start:0","0:start:2","0:end:5","1:start:6",
                          "1:end:6","0:end:7"]
    Output: [7,1]

Constraints:
    1 <= n <= 100
    1 <= logs.length <= 500
    0 <= function_id < n
    0 <= timestamp <= 10^9
    No two start events will happen at the same timestamp.
    No two end events will happen at the same timestamp.
    Each function has an "end" log for each "start" log.

Approach (Stack + "previous time" cursor):
    Treat time as half-open intervals. Keep `prev`, the first time unit not
    yet credited to anyone.
    - On "start" at t: the function on top of the stack (if any) ran during
      [prev, t), so credit it t - prev. Push the new id; prev = t.
    - On "end" at t: an end at t means "end of timestamp t", i.e. time
      t + 1 exclusive. The top function ran [prev, t + 1); credit
      t + 1 - prev, pop it, and set prev = t + 1.
    Every time unit is credited to exactly the function on top of the stack
    at that moment, which is precisely the definition of exclusive time.

Complexity:
    Time:  O(L) for L logs
    Space: O(L) for the stack

Alternative (stack of [id, start, child_time]):
    Push frames with the start time and the total time consumed by children.
    On end, duration = end - start + 1; exclusive = duration - child_time;
    add the full duration to the parent's child_time.
"""
from typing import List


def exclusive_time(n: int, logs: List[str]) -> List[int]:
    result = [0] * n
    stack: List[int] = []
    prev = 0
    for log in logs:
        fid_s, kind, ts_s = log.split(":")
        fid, ts = int(fid_s), int(ts_s)
        if kind == "start":
            if stack:
                result[stack[-1]] += ts - prev
            stack.append(fid)
            prev = ts
        else:
            result[stack.pop()] += ts + 1 - prev
            prev = ts + 1
    return result


def exclusive_time_frames(n: int, logs: List[str]) -> List[int]:
    """Alternative: frames track their own start and children's total time."""
    result = [0] * n
    stack: List[list] = []  # [fid, start, child_time]
    for log in logs:
        fid_s, kind, ts_s = log.split(":")
        fid, ts = int(fid_s), int(ts_s)
        if kind == "start":
            stack.append([fid, ts, 0])
        else:
            f, start, child = stack.pop()
            duration = ts - start + 1
            result[f] += duration - child
            if stack:
                stack[-1][2] += duration
    return result


if __name__ == "__main__":
    cases = [
        (2, ["0:start:0", "1:start:2", "1:end:5", "0:end:6"], [3, 4]),
        (1, ["0:start:0", "0:start:2", "0:end:5", "0:start:6", "0:end:6", "0:end:7"], [8]),
        (2, ["0:start:0", "0:start:2", "0:end:5", "1:start:6", "1:end:6", "0:end:7"], [7, 1]),
        (1, ["0:start:0", "0:end:0"], [1]),                       # single unit
        (2, ["0:start:0", "0:end:0", "1:start:1", "1:end:1"], [1, 1]),  # sequential
        (3, ["0:start:0", "1:start:1", "2:start:2", "2:end:3", "1:end:4", "0:end:5"],
         [2, 2, 2]),                                               # deep nesting
        (1, ["0:start:0", "0:end:1000000000"], [1000000001]),     # large timestamps
    ]
    for fn in (exclusive_time, exclusive_time_frames):
        for n, logs, expected in cases:
            got = fn(n, logs)
            assert got == expected, (fn.__name__, logs, got, expected)

    print("All tests passed for 636. Exclusive Time of Functions")

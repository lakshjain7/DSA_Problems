"""
1870. Minimum Speed to Arrive on Time
Difficulty: Medium
Topics: Array, Binary Search (on the answer)

Problem
-------
You are given a floating-point number `hour`, the amount of time you have to
reach the office. To commute, you must take `n` trains in sequential order.
You are also given an integer array `dist` of length `n`, where `dist[i]`
describes the distance (in kilometers) of the i-th train ride.

Each train can only depart at an integer hour, so you may need to wait in
between each train ride. For example, if the 1st train ride takes 1.5 hours,
you must wait an additional 0.5 hours before you can depart on the 2nd train
ride at the 2 hour mark.

Return the minimum positive integer speed (in kilometers per hour) that all
the trains must travel at for you to reach the office on time, or -1 if it
is impossible to be on time.

Tests are generated such that the answer will not exceed 10^7 and `hour`
will have at most two digits after the decimal point.

Example 1:
    Input: dist = [1,3,2], hour = 6
    Output: 1
    Explanation: At speed 1: 1 + 3 + 2 = 6 hours exactly.

Example 2:
    Input: dist = [1,3,2], hour = 2.7
    Output: 3
    Explanation: At speed 3: 1/3 -> wait to 1, 3/3 = 1 -> at 2, 2/3 -> 2.67.

Example 3:
    Input: dist = [1,3,2], hour = 1.9
    Output: -1
    Explanation: The 3rd train can depart at hour 2 at the earliest.

Constraints:
    n == dist.length
    1 <= n <= 10^5
    1 <= dist[i] <= 10^5
    1 <= hour <= 10^9
    There will be at most two digits after the decimal point in hour.

Approach — Binary search on the answer
--------------------------------------
Total travel time T(s) is non-increasing in the speed s: a faster train never
arrives later. So the set of feasible speeds is an upward-closed interval
[s*, 10^7], and we binary search for its left end s*.

    T(s) = sum(ceil(d / s) for d in dist[:-1]) + dist[-1] / s

The first n-1 rides are rounded up (we wait for the next integer departure);
the last ride is not, since we just arrive.

Precision: rather than comparing floats, scale everything by 100 (hour has at
most two decimals) and by s, so the check is pure integer arithmetic:

    (sum_ceil * s + dist[-1]) * 100 <= H * s     where H = round(hour * 100)

Quick rejection: every one of the first n-1 rides takes at least 1 whole
hour, and the last takes > 0, so if hour <= n - 1 no speed works.

Complexity
----------
Time:  O(n log M), M = 10^7 (about 24 iterations of an O(n) check).
Space: O(1) extra.
"""

from typing import List


def min_speed_on_time(dist: List[int], hour: float) -> int:
    n = len(dist)
    H = round(hour * 100)  # hour in hundredths, exact integer
    if H <= (n - 1) * 100:
        return -1

    def on_time(s: int) -> bool:
        whole = 0
        for d in dist[:-1]:
            whole += (d + s - 1) // s  # ceil(d / s)
        # whole + dist[-1]/s <= H/100   <=>   (whole*s + last)*100 <= H*s
        return (whole * s + dist[-1]) * 100 <= H * s

    lo, hi = 1, 10**7
    if not on_time(hi):
        return -1
    while lo < hi:
        mid = (lo + hi) // 2
        if on_time(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


# ---------------------------------------------------------------------------
# Alternative — tighter upper bound
# ---------------------------------------------------------------------------
# The answer never needs to exceed max(dist) unless the slack on the final
# ride is less than one hour; in that case the last ride needs speed
# dist[-1] / fractional_slack. Bounding hi by
#     max(max(dist), ceil(dist[-1] * 100 / (H - (n-1)*100)))
# shrinks the search range, which is useful when 10^7 is not given.
def min_speed_on_time_tight(dist: List[int], hour: float) -> int:
    n = len(dist)
    H = round(hour * 100)
    slack = H - (n - 1) * 100  # hundredths of an hour left for the last ride
    if slack <= 0:
        return -1
    hi = max(max(dist), -(-dist[-1] * 100 // slack))

    def on_time(s: int) -> bool:
        whole = sum((d + s - 1) // s for d in dist[:-1])
        return (whole * s + dist[-1]) * 100 <= H * s

    lo = 1
    while lo < hi:
        mid = (lo + hi) // 2
        if on_time(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo if on_time(lo) else -1


def _brute(dist: List[int], hour: float, limit: int = 2000) -> int:
    from fractions import Fraction
    H = Fraction(round(hour * 100), 100)
    for s in range(1, limit + 1):
        t = sum(-(-d // s) for d in dist[:-1]) + Fraction(dist[-1], s)
        if t <= H:
            return s
    return -1


if __name__ == "__main__":
    for f in (min_speed_on_time, min_speed_on_time_tight):
        assert f([1, 3, 2], 6) == 1
        assert f([1, 3, 2], 2.7) == 3
        assert f([1, 3, 2], 1.9) == -1
        # single train: just distance / hour
        assert f([5], 1.0) == 5
        assert f([5], 2.5) == 2
        assert f([1], 1.0) == 1
        # hour exactly n-1 -> impossible
        assert f([1, 1, 1], 2.0) == -1
        # tiny slack on last ride forces huge speed
        assert f([1, 1, 100000], 2.01) == 10**7
        # precision trap: 2.01 hours with distances that land exactly on it
        assert f([1, 1, 1], 2.01) == 100

    import random
    random.seed(7)
    for _ in range(400):
        n = random.randint(1, 6)
        dist = [random.randint(1, 30) for _ in range(n)]
        hour = random.randint(100, 1500) / 100
        b = _brute(dist, hour)
        a = min_speed_on_time(dist, hour)
        if b != -1:
            assert a == b, (dist, hour, a, b)
        assert min_speed_on_time_tight(dist, hour) == a, (dist, hour)

    print("All tests passed for 1870. Minimum Speed to Arrive on Time")

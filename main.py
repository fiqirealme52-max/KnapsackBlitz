"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads every ``<id>.in`` batch from /input and writes the optimal total value
per case to /output/<id>.out.  Input format per file: first integer T, then
# Revision note: header comment only; solver logic unchanged.
per case ``N W`` followed by N ``weight value`` pairs.  One answer line per
case, in input order.

Method choice per case (n = usable items, i.e. weight <= W and value > 0):
  * nothing usable            -> 0
  * every usable item fits    -> sum of values
  * cheap DP (n*W or n*total-value small) -> DP over capacities / values
    with list-comprehension inner loops (the fastest pure-Python form)
  * otherwise                 -> Pareto-frontier ("best pairs") search with
    a hard work/size budget; it is exact and is dramatically faster than
    the DPs whenever the frontier stays small (correlated weights/values)
  * fallback on budget abort  -> cheapest DP, else meet-in-the-middle
    (n <= 30), else the smaller-dimension DP
"""

import os
from bisect import bisect_right

# Frontier search limits: keep the fast path cheap; aborting just falls
# back to a DP / meet-in-the-middle whose cost is bounded by the task.
_F_MAX = 2000
_WORK_BUDGET = 60000
_DP_LIMIT = 2000000
_DP_CHEAP = 60000


def _dp_cap(items, W):
    """Max value with capacity W; DP over capacities, list-comp inner loop."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [x if x >= y else y
                  for x, y in zip(dp[w:], map(v.__add__, dp))]
    return dp[W]


def _dp_val(items, totV, totW, W):
    """Min weight per exact value; answer is the largest value fitting W."""
    inf = totW + 1
    dp = [inf] * (totV + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [x if x <= y else y
                  for x, y in zip(dp[v:], map(w.__add__, dp))]
    for val in range(totV, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _frontier(items, W):
    """Exact Pareto-frontier search.

    Keeps the nondominated (weight, value) pairs, sorted by weight with
    strictly increasing values.  Returns the best value, or None if the
    frontier grows past the budget (caller falls back to a DP / MITM).
    """
    front = [(0, 0)]
    work = 0
    for w, v in items:
        f = len(front)
        if f > _F_MAX:
            return None
        work += 3 * f
        if work > _WORK_BUDGET:
            return None
        add = [(fw + w, fv + v) for fw, fv in front if fw + w <= W]
        if not add:
            continue
        pruned = []
        best = -1
        i = j = 0
        nf = len(front)
        na = len(add)
        while i < nf or j < na:
            if j >= na or (i < nf and front[i] <= add[j]):
                cw, cv = front[i]
                i += 1
            else:
                cw, cv = add[j]
                j += 1
            if cv > best:
                best = cv
                if pruned and pruned[-1][0] == cw:
                    pruned[-1] = (cw, cv)
                else:
                    pruned.append((cw, cv))
        front = pruned
    return front[-1][1]


def _subsets(part, W):
    sums = [(0, 0)]
    for w, v in part:
        sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
    return sums


def _mitm(items, W):
    """Meet in the middle (n <= 30)."""
    h = len(items) // 2
    a = _subsets(items[:h], W)
    b = _subsets(items[h:], W)
    b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in b:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in a:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def _solve_case(items, W, totW, totV):
    n = len(items)
    if n == 0:
        return 0
    if totW <= W:
        return totV
    cap_cost = n * W
    val_cost = n * totV
    cap_ok = cap_cost <= _DP_LIMIT
    val_ok = val_cost <= _DP_LIMIT
    if cap_ok and val_ok:
        use_cap = cap_cost <= val_cost
        cheap = cap_cost if use_cap else val_cost
    elif cap_ok:
        use_cap = True
        cheap = cap_cost
    elif val_ok:
        use_cap = False
        cheap = val_cost
    else:
        cheap = None
    if cheap is not None and cheap <= _DP_CHEAP:
        if use_cap:
            return _dp_cap(items, W)
        return _dp_val(items, totV, totW, W)
    ans = _frontier(items, W)
    if ans is not None:
        return ans
    if cheap is not None:
        if use_cap:
            return _dp_cap(items, W)
        return _dp_val(items, totV, totW, W)
    if n <= 30:
        return _mitm(items, W)
    # Unreachable under the task guarantees; still answer correctly by
    # the smaller-dimension DP rather than failing.
    if W <= totV:
        return _dp_cap(items, W)
    return _dp_val(items, totV, totW, W)


def solve_nums(nums):
    """Solve all cases from a flat int list; returns the answer list."""
    if not nums:
        return []
    t = nums[0]
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        n_in = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        iappend = items.append
        totW = 0
        totV = 0
        for _ in range(n_in):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v:
                iappend((w, v))
                totW += w
                totV += v
        append(_solve_case(items, W, totW, totV))
    return out


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        nums = list(map(int, data.split())) if data else []
        answers = solve_nums(nums)
        text = "\n".join(map(str, answers))
        if text:
            text += "\n"
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(text.encode())


if __name__ == "__main__":
    main()

import os
import sys
from bisect import bisect_right


def dp_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        dp[w:] = [b + v if b + v > a else a for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, W, total_v):
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        dp[v:] = [b + w if b + w < a else a for a, b in zip(dp[v:], dp)]
    for val in range(total_v, 0, -1):
        if dp[val] <= W:
            return val
    return 0


def _subsets_pruned(items, W):
    subs = [(0, 0)]
    for wi, vi in items:
        subs += [(w + wi, v + vi) for w, v in subs if w + wi <= W]
    subs.sort()
    pruned_w = []
    pruned_v = []
    best = -1
    for w, v in subs:
        if v > best:
            best = v
            pruned_w.append(w)
            pruned_v.append(v)
    return pruned_w, pruned_v


def meet_in_middle(items, W):
    half = len(items) // 2
    aw, av = _subsets_pruned(items[:half], W)
    bw, bv = _subsets_pruned(items[half:], W)
    # iterate over the smaller frontier, binary-search the other
    if len(aw) > len(bw):
        aw, av, bw, bv = bw, bv, aw, av
    ans = 0
    for w, v in zip(aw, av):
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
        elif v > ans:
            ans = v
    return ans


def pareto(items, W):
    # Sparse DP: frontier of nondominated (weight, value) pairs,
    # weights ascending, values strictly increasing.
    fw = [0]
    fv = [0]
    for wi, vi in items:
        nw = []
        nv = []
        for w, v in zip(fw, fv):
            if w + wi <= W:
                nw.append(w + wi)
                nv.append(v + vi)
        # merge fw/fv with nw/nv (both sorted by weight), keep max value per weight
        merged_w = []
        merged_v = []
        i = j = 0
        lf, ln = len(fw), len(nw)
        while i < lf and j < ln:
            if fw[i] < nw[j]:
                merged_w.append(fw[i]); merged_v.append(fv[i]); i += 1
            elif nw[j] < fw[i]:
                merged_w.append(nw[j]); merged_v.append(nv[j]); j += 1
            else:
                merged_w.append(fw[i])
                merged_v.append(fv[i] if fv[i] >= nv[j] else nv[j])
                i += 1; j += 1
        while i < lf:
            merged_w.append(fw[i]); merged_v.append(fv[i]); i += 1
        while j < ln:
            merged_w.append(nw[j]); merged_v.append(nv[j]); j += 1
        # prune dominated: keep only strictly increasing values
        fw = []
        fv = []
        best = -1
        for w, v in zip(merged_w, merged_v):
            if v > best:
                best = v
                fw.append(w); fv.append(v)
    return fv[-1]


def solve_one(items, W, sum_w, sum_v):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if sum_w <= W:
        return sum_v
    cost_cap = n * (W + 1)
    cost_val = n * (sum_v + 1)
    if cost_cap <= 4_000_000 and cost_cap <= cost_val:
        return dp_capacity(items, W)
    if cost_val <= 4_000_000:
        return dp_value(items, W, sum_v)
    if n <= 34:
        return meet_in_middle(items, W)
    # Fallback: whichever DP is cheaper if it is still tractable,
    # otherwise the sparse Pareto frontier.
    if cost_cap <= 20_000_000 and cost_cap <= cost_val:
        return dp_capacity(items, W)
    if cost_val <= 20_000_000:
        return dp_value(items, W, sum_v)
    return pareto(items, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    in_name = names[0]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]; pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]; W = nums[pos + 1]; pos += 2
        items = []
        ap = items.append
        sum_w = 0
        sum_v = 0
        for _ in range(n):
            w = nums[pos]; v = nums[pos + 1]; pos += 2
            if w <= W and v:
                ap((w, v))
                sum_w += w
                sum_v += v
        out.append(str(solve_one(items, W, sum_w, sum_v)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()

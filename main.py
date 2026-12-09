import os
import sys
from bisect import bisect_right


def dp_capacity(items, cap):
    size = cap + 1
    dp = [0] * size
    for w, v in items:
        # C-level max over the shifted row beats a Python inner loop.
        cand = [x + v for x in dp[:size - w]]
        dp[w:] = list(map(max, dp[w:], cand))
    return dp[cap]


def dp_value(items, cap, total_value):
    inf = cap + 1
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        cand = [x + w if x < inf else inf for x in dp[:total_value + 1 - v]]
        dp[v:] = list(map(min, dp[v:], cand))
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def meet_in_middle(items, cap):
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        pairs = [(0, 0)]
        for w, v in part:
            pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
        return pairs

    # Pareto-prune the right half: sorted by weight, keep rising best values.
    right_pairs = sorted(subsets(right))
    weights = []
    best = []
    top = -1
    for w, v in right_pairs:
        if v > top:
            top = v
            weights.append(w)
            best.append(v)
    answer = 0
    for w, v in subsets(left):
        i = bisect_right(weights, cap - w) - 1
        total = v + best[i]
        if total > answer:
            answer = total
    return answer


def solve_case(items, cap):
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_weight = sum(w for w, _ in usable)
    total_value = sum(v for _, v in usable)
    if total_weight <= cap:
        return total_value
    n = len(usable)
    if n <= 30 and n * cap > 2_000_000 and n * total_value > 2_000_000:
        return meet_in_middle(usable, cap)
    if cap <= total_value:
        return dp_capacity(usable, cap)
    return dp_value(usable, cap, total_value)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n, cap = nums[i], nums[i + 1]
        i += 2
        items = []
        for _ in range(n):
            items.append((nums[i], nums[i + 1]))
            i += 2
        out.append(str(solve_case(items, cap)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()

[![0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/fiqirealme52-max/KnapsackBlitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/fiqirealme52-max/KnapsackBlitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

One Python 3.13 program (`main.py`, standard library only, no network) that
solves batches of exact 0/1 knapsack cases. It reads every `<id>.in` file from
`/input` and writes one optimal total value per case to `/output/<id>.out`.

## Approach

Each case is dispatched to the cheapest exact method for the bound it meets:

| Case shape | Method |
|---|---|
| No usable item (`weight > W` or `value = 0`) | `0` |
| All usable items fit (`total weight <= W`) | Sum of values |
| `n * W <= 2,000,000` and cheapest | DP over capacities |
| `n * total-value <= 2,000,000` and cheapest | DP over values (min weight per value) |
| Otherwise, frontier stays small | Exact Pareto-frontier ("best pairs") search |
| Frontier budget exceeded, `n <= 30` | Meet in the middle |
| Anything else (not reachable under the stated bounds) | Smaller-dimension DP |

Speed notes:

- Input is parsed once with `map(int, data.split())`; output is a single
  `"\n".join` + one write.
- Both DPs use a list-comprehension inner loop with `map(v.__add__, dp)`
  (C-level addition) and a conditional expression instead of `max()`/`min()`
  calls — measured ~1.6x faster than `list(map(max, ...))` and ~4x faster
  than an explicit descending loop on the same cells.
- The Pareto frontier keeps only nondominated `(weight, value)` pairs,
  merged from two sorted lists in one linear pass (no re-sort per item).
  It finishes the `N=150, W=8000` case in ~6 ms where the capacity DP
  needs ~244 ms, and the random `n=30` meet-in-the-middle cases in ~3 ms
  vs ~50 ms. It is guarded by hard caps (frontier size 2000, work budget
  60000 element visits): when a case makes the frontier explode (e.g.
  value almost proportional to weight, where nearly every subset is
  nondominated), it aborts early and falls back to a DP / meet-in-the-middle,
  so the worst case is a bounded ~12 ms of wasted work plus the DP.
- Zero-value items are dropped while filtering (they can never help), and
  items heavier than `W` are dropped before any method runs.

## Verification

Tested against independent references (brute force for small `n`, a
textbook explicit-loop DP, and a separately written meet-in-the-middle):
hand-made edge cases (`N=0`, `W=0`, all too heavy, exact fit, zero values,
greedy traps), 200 small random cases, the capacity-DP regime (`N=150,
W=8000`; `N=20000, W=60`), the value-DP regime (`N=500`, values 1–4),
meet-in-the-middle (`n=26/28/30`, random and weight-correlated values),
all-fit batches (`N=15000`), and the four public kit examples. All answers
match; timings are reported in the submission notes.

## License

MIT — see `LICENSE`.

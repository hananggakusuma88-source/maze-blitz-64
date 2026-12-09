# maze-blitz-64

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hananggakusuma88-source/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hananggakusuma88-source/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz — Fastest Exact Shortest-Path Solver

Entry for the make.fun bounty **“64-Maze Blitz: Fastest Python Solver Wins”**
(`u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`).

`main.py` reads a batch of grid mazes and writes the minimum number of
4-directional steps from `S` to `E` for each maze, or `-1` if `E` cannot be
reached. Python 3.13, standard library only, no network.

## Input / output (grading mode)

The grader runs `python3 -P -s main.py` once per test case. The program reads
the case's only file in `/input` (`/input/<id>.in`) and writes its answers to
`/output/<id>.out` — one integer per line, in input order.

Input format:

```text
T
R C
<row 1>
...
<row R>
... (repeated T times)
```

- `1 ≤ T ≤ 64`, `2 ≤ R, C ≤ 120`
- Each row has exactly `C` characters: `.` open, `#` wall, `S` start, `E` exit
- Exactly one `S` and one `E` per maze, on different cells
- One test holds at most 250,000 cells in total; each test must finish in
  under 0.75 s of wall time, interpreter start included

When no `/input` file is present (e.g. the listing's sample check), the
program reads stdin and writes stdout instead:

```sh
python3 main.py < sample.txt
```

## Method

**Bitset BFS.** The whole grid becomes one big integer — one bit per cell,
plus a guard bit at each row's ends so a sideways step can never wrap to the
next row. One BFS layer is a handful of C-level big-int shifts/ors/ands
(`(f<<1)|(f>>1)|(f<<stride)|(f>>stride)` masked by the unvisited open
cells), so a layer costs about a microsecond no matter how wide the frontier
is. Parsing is C-level too (`bytes.split`, `bytes.translate`, one `int(..., 2)`
per maze).

**Corridor fallback.** A bitset layer costs a whole-grid operation even when
the frontier is two cells — wasteful on a 7,000-step serpentine corridor.
A probe watches the frontier's size: if it is still tiny (≤ 10 cells) after
32 layers, the search restarts as a plain cell BFS (flat grid, list queue),
which only visits the corridor. Open grids, random walls, rooms and braided
mazes all keep the bitset, where it wins by a wide margin.

## Local results (this machine, Python 3.13)

| Test | Result | Whole program (incl. ~30 ms start-up) |
| --- | --- | --- |
| `ex1-brief` (listing sample) | `8`, `-1` ✓ | ~25 ms |
| `ex2-edges` (15 edge mazes) | matches reference ✓ | ~25 ms |
| `p1-practice` (40 mazes, ~212k cells) | matches reference ✓ | ~40 ms |
| 120×120 serpentine (path 7,259) | matches plain BFS ✓ | ~27 ms |
| 17× 120×120 random walls (~245k cells) | matches plain BFS ✓ | ~30 ms |
| 64 mixed mazes (~239k cells) | matches plain BFS ✓ | ~36 ms |

For comparison, a plain deque BFS needs ~140 ms on the practice test alone,
and the kit's reference BFS takes 0.19–0.22 s on it (on make.fun's graders).

Correctness was also checked against an independent deque BFS on 1,070
random mazes (open, random walls, serpentine, rooms, pockets) and 120
braided/perfect mazes — all answers match.

## Files

- `main.py` — the whole solver (the entry point the grader runs)
- `README.md` — this file
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.

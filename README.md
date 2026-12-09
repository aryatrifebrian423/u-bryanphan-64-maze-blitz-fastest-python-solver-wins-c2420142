# 64-Maze Blitz — Flat-Grid Bidirectional BFS Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aryatrifebrian423/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aryatrifebrian423/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Built for the [make.fun 64-Maze Blitz bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

One program, `main.py`, finds the exact shortest path through a batch of
grid mazes as fast as Python allows: it reads `/input/<id>.in`, writes one
step count per maze to `/output/<id>.out`, and nothing else. Python 3.13,
standard library only, no network.

## How it works

**Bidirectional breadth-first search over one flat grid.** Each maze is
laid out once as a single `bytearray` padded with a wall border, so a
neighbour check needs no bounds test and a step left from column 0 can
never land on the row above. The search grows one full layer at a time
from the start and from the exit, strictly alternating, and the first
layer that touches the other side's marks is the answer — keeping the two
searches in lockstep like this makes the first touch always lie on the
shortest path, so no per-cell distance table is needed and the inner loop
is a few `bytearray` reads per cell.

That also makes unreachable mazes cheap: when the exit (or the start)
sits in a small walled pocket, its side exhausts after a few layers and
the search stops at once instead of flooding the whole open grid.

**Fast input parsing.** The whole file is read at once and split on
newlines; each row is turned into wall/open bytes with a single
`bytes.translate` call, and the start and exit are found with `bytes.find`
while the rows are copied in.

## Input and output

Input, read whole at once:

```text
T
R C
< R lines of C characters: '.' open, '#' wall, 'S' start, 'E' exit >
...
```

Output: one line per maze, in input order, the fewest 4-directional steps
from `S` to `E`, or `-1` if `E` cannot be reached. The answer counts
steps, not cells on the path.

Edge cases handled: `S` next to `E` (answer 1), `S` or `E` boxed in by
walls, mazes 2 by 120 and 120 by 2, non-square mazes, paths up to
thousands of steps, and batches of up to 64 mazes totalling 250,000 cells.

## Measured speed (local, Python 3.12)

| Test | Time |
| --- | --- |
| Practice test, 40 mazes, ~212,000 cells | 0.020 s in-process, 0.050–0.057 s whole process |
| 17 open 120 by 120 grids (~245,000 cells) | 0.072 s |
| 26 mazes with the exit in a walled pocket | 0.002 s |
| Single 120 by 120 serpentine corridor | 0.004 s |

For comparison, the same solver with a plain single-ended BFS takes
0.043 s on the practice test and 0.149 s on the pocket test. The graders
run Python about 4 times slower than a fast laptop and the cap is 0.75 s
per test, so the practice test has a wide margin.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

No dependencies, no build step, no arguments. Under `grade-local
--driver process` the input and output directories arrive as
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` instead, and those take
precedence when set. With no input file present, the program falls back
to reading standard input and writing standard output, so the listing's
sample check works too — that path never runs under grading.

---

<sub>Entered on [make.fun](https://make.fun/?ref=2tg9044f&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>

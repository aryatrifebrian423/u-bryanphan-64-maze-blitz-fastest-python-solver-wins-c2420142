"""Fastest exact shortest-path solver for batches of grid mazes.

Reads the batch of mazes from /input/<id>.in (the only file in /input) and
writes one shortest-path step count per maze to /output/<id>.out. Standard
input is closed and standard output is not read during grading, so
everything goes through those two files. Under grade-local --driver process
the two directories arrive as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
instead, and those take precedence when set.

Input: first line T (1..64), then per maze a line "R C" (2..120 each),
then R lines of exactly C characters: '.' open, '#' wall, 'S' start,
'E' exit. Exactly one S and one E per maze, on different cells.
Output: T lines, one integer per maze in input order, the fewest
4-directional steps from S to E, or -1 if E cannot be reached.

Method: bidirectional breadth-first search over one flat grid padded with
a wall border, so neighbour checks need no bounds tests and a step left
from column 0 can never land on the row above. The grid is a bytearray:
1 = wall, 0 = open, 2 = reached from S, 3 = reached from E. Both searches
expand one full layer at a time, strictly alternating (S, E, S, E, ...),
and the first layer that touches the other side's marks is the answer:
with the two searches kept in lockstep like this, the first touch is
always on the shortest path, so no per-cell distance table is needed.
That keeps the inner loop to a few bytearray reads per cell and makes
unreachable mazes cheap too: when E (or S) sits in a small walled pocket,
its side exhausts after a few layers and the search stops at once instead
of flooding the whole open grid.

Python 3.13, standard library only, no network, no threads, no sleeps.
"""

import os
import sys

# '#' (35) -> 1 (wall); every other byte -> 0 (open, including S and E).
_TABLE = bytes(1 if i == 35 else 0 for i in range(256))


def _bfs(grid, width, start, goal):
    """Shortest 4-directional steps from start to goal on the flat grid.

    grid is a bytearray the caller built with a wall border: 1 wall,
    0 open. Marks cells 2 (from start) and 3 (from goal) as it goes.
    Returns the step count, or -1 when goal cannot be reached.
    """
    grid[start] = 2
    grid[goal] = 3
    front_s = [start]
    front_e = [goal]
    dist_s = 0
    dist_e = 0
    while front_s and front_e:
        # One layer out from the start.
        dist_s += 1
        nxt = []
        append = nxt.append
        for cell in front_s:
            n = cell - 1
            v = grid[n]
            if v == 0:
                grid[n] = 2
                append(n)
            elif v == 3:
                return dist_s + dist_e
            n = cell + 1
            v = grid[n]
            if v == 0:
                grid[n] = 2
                append(n)
            elif v == 3:
                return dist_s + dist_e
            n = cell - width
            v = grid[n]
            if v == 0:
                grid[n] = 2
                append(n)
            elif v == 3:
                return dist_s + dist_e
            n = cell + width
            v = grid[n]
            if v == 0:
                grid[n] = 2
                append(n)
            elif v == 3:
                return dist_s + dist_e
        front_s = nxt
        if not front_s:
            return -1
        # One layer out from the goal.
        dist_e += 1
        nxt = []
        append = nxt.append
        for cell in front_e:
            n = cell - 1
            v = grid[n]
            if v == 0:
                grid[n] = 3
                append(n)
            elif v == 2:
                return dist_s + dist_e
            n = cell + 1
            v = grid[n]
            if v == 0:
                grid[n] = 3
                append(n)
            elif v == 2:
                return dist_s + dist_e
            n = cell - width
            v = grid[n]
            if v == 0:
                grid[n] = 3
                append(n)
            elif v == 2:
                return dist_s + dist_e
            n = cell + width
            v = grid[n]
            if v == 0:
                grid[n] = 3
                append(n)
            elif v == 2:
                return dist_s + dist_e
        front_e = nxt
        if not front_e:
            return -1
    return -1


def solve(data):
    """Solve every maze in the raw input bytes; return the output text."""
    lines = data.split(b"\n")
    total = int(lines[0])
    pos = 1
    answers = []
    for _ in range(total):
        parts = lines[pos].split()
        pos += 1
        rows = int(parts[0])
        cols = int(parts[1])
        width = cols + 2
        grid = bytearray(b"\x01") * ((rows + 2) * width)
        start = -1
        goal = -1
        for r in range(rows):
            row = lines[pos]
            pos += 1
            off = (r + 1) * width + 1
            grid[off:off + cols] = row.translate(_TABLE)
            if start < 0:
                j = row.find(b"S")
                if j >= 0:
                    start = off + j
            if goal < 0:
                j = row.find(b"E")
                if j >= 0:
                    goal = off + j
        answers.append(str(_bfs(grid, width, start, goal)))
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as handle:
            data = handle.read()
        text = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as handle:
            handle.write(text)
        return
    # No input file: fall back to the listing's sample check, which pipes
    # the sample through standard input and reads standard output. This
    # path never runs under grading (there /input always holds the case).
    try:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
    except Exception:
        pass


if __name__ == "__main__":
    main()

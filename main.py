#!/usr/bin/env python3
"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch of mazes from /input/<id>.in and writes one answer per maze to
/output/<id>.out (the grading mode). When no /input file is present it reads
stdin and writes stdout instead, so the listing's sample check also works.

Method: bitset BFS. Each maze is one big integer: one bit per cell (plus a
guard bit on each side of every row so a sideways step can never wrap to the
next row). One BFS layer is a handful of C-level big-int shifts/ors/ands, so
a whole layer costs ~1 us no matter how wide the frontier is. 'S' and 'E'
are open cells; exactly one of each per maze; answer -1 when unreachable.

Python 3.13, standard library only, no network.
"""

import os
import sys

# '.' 'S' 'E' -> open bit '1', '#' -> wall bit '0' (bytes.translate table).
_TABLE = bytes.maketrans(b".SE#", b"1110")


def cell_bfs(rows, r_count, c_count, sr, sc, er, ec):
    """Plain BFS over cells (flat grid, list queue). Best when the frontier
    stays narrow for a long path: a one-cell-wide corridor, spiral or
    perfect maze. The grid is padded with a wall row/column on every side,
    so neighbours need no bounds check."""
    stride = c_count + 2
    guard = b"#" * stride
    grid = guard + b"".join(b"#" + row + b"#" for row in rows) + guard
    s_idx = (sr + 1) * stride + 1 + sc
    e_idx = (er + 1) * stride + 1 + ec
    dist = [-1] * ((r_count + 2) * stride)
    dist[s_idx] = 0
    queue = [s_idx]
    head = 0
    append = queue.append
    while head < len(queue):
        u = queue[head]
        head += 1
        d = dist[u] + 1
        for v in (u - 1, u + 1, u - stride, u + stride):
            if grid[v] != 35 and dist[v] < 0:
                if v == e_idx:
                    return d
                dist[v] = d
                append(v)
    return -1


def solve_one(rows, r_count, c_count):
    """Shortest 4-directional path length from 'S' to 'E', or -1.

    rows: list of bytes, each exactly c_count chars of . # S E.

    Bitset BFS: the whole grid is one big integer (one bit per cell, a
    guard bit at each row's ends so a sideways step can never wrap to the
    next row), so one BFS layer is a handful of C-level big-int ops.
    A probe watches the frontier's size: if it is still tiny after 32
    layers (a long narrow corridor, spiral or perfect maze, where a layer
    costs a whole-grid operation for two cells), the search restarts as a
    plain cell BFS, which is far cheaper there. Every other shape keeps
    the bitset, which wins by a wide margin.
    """
    stride = c_count + 2
    # One bit-string for the whole grid: per row '0' + bits + '0' (guards),
    # row 0 first (most significant). int(..., 2) is C-level fast.
    bits = b"".join(b"0" + row.translate(_TABLE) + b"0" for row in rows)
    open_mask = int(bits, 2)
    total_bits = r_count * stride

    sr = sc = er = ec = -1
    for r, row in enumerate(rows):
        j = row.find(b"S")
        if j >= 0:
            sr, sc = r, j
        j = row.find(b"E")
        if j >= 0:
            er, ec = r, j
        if sr >= 0 and er >= 0:
            break
    s_bit = total_bits - 1 - (sr * stride + 1 + sc)
    e_bit = total_bits - 1 - (er * stride + 1 + ec)

    frontier = 1 << s_bit
    unvisited = open_mask ^ frontier  # open cells not yet visited (S removed)
    target = 1 << e_bit
    dist = 0
    narrow = True  # stays True only while the frontier stays tiny
    while True:
        nxt = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & unvisited
        if not nxt:
            return -1
        dist += 1
        if nxt & target:
            return dist
        if dist in (16, 24, 32):
            if nxt.bit_count() > 10:
                narrow = False
            elif dist == 32 and narrow:
                # Long narrow corridor: the bitset pays a whole-grid
                # operation per layer for a couple of cells; restart as a
                # cell BFS, which only visits the corridor.
                return cell_bfs(rows, r_count, c_count, sr, sc, er, ec)
        unvisited ^= nxt
        frontier = nxt


def solve(data):
    """data: whole input bytes. Returns the answer text (bytes, no trailing LF)."""
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r_count = int(toks[i])
        c_count = int(toks[i + 1])
        i += 2
        rows = toks[i : i + r_count]
        i += r_count
        out.append(str(solve_one(rows, r_count, c_count)))
    return "\n".join(out).encode("ascii")


def _find_input():
    """(input_dir, input_name) for grading mode, or None for stdin mode."""
    for cand in (os.environ.get("MAKEFUN_INPUT_DIR"), "/input"):
        if cand and os.path.isdir(cand):
            names = sorted(n for n in os.listdir(cand) if n.endswith(".in"))
            if names:
                return cand, names[0]
    return None


def main():
    found = _find_input()
    if found is None:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        sys.stdout.buffer.write(b"\n")
        return
    in_dir, name = found
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "wb") as fh:
        fh.write(solve(data))
        fh.write(b"\n")


if __name__ == "__main__":
    main()

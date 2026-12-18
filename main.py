# SPDX-License-Identifier: MIT
"""Fastest maze shortest-path solver.

Reads one input file holding one or more mazes separated by a blank line
and writes one answer per maze: the number of moves in a shortest path
from S to E (4-directional), or -1 when E is unreachable.

Algorithm: bidirectional breadth-first search, one whole level at a
time, always expanding the smaller frontier.  Each maze is copied into
a bytearray padded with a one-cell wall border, so neighbour lookups
never need bounds checks and can never wrap around an edge.  Cells
claimed by the search from S are marked with byte 1 and cells claimed
from E with byte 2, overwriting the '.' that was there; walls stay '#'
and unclaimed open cells stay '.'.

When expanding a level of one side touches a cell claimed by the other
side, that cell must belong to the other side's current frontier (had
the other side already expanded it, it would either have claimed the
cell we are expanding from or have met us then), so the shortest path
length is da + 1 + db where da and db are the two frontier distances.
Expanding level by level from both ends keeps that first meeting
optimal: any shorter path would already have produced a meeting.

Two shortcuts skip the search where the answer is immediate: a maze
with no walls at all is answered by the Manhattan distance, and a
single row or single column is a corridor that is either blocked by a
wall between S and E or a straight walk.  The inner loops compare
against literal byte values (46 for '.', 1 and 2 for the two claim
markers) to keep global lookups out of the hot path.
"""

import os


def solve_maze(chunk):
    """Return the shortest S->E move count for one maze, or -1.

    chunk is the maze as bytes: rows of '#', '.', 'S', 'E' joined by
    single LF bytes, with no trailing LF.
    """
    nl = chunk.find(b"\n")
    width = nl if nl >= 0 else len(chunk)

    if b"#" not in chunk:
        # No walls: a monotone walk always exists.
        s_row, s_col = divmod(chunk.find(b"S"), width + 1)
        e_row, e_col = divmod(chunk.find(b"E"), width + 1)
        return abs(s_row - e_row) + abs(s_col - e_col)

    if nl < 0 or width == 1:
        # One row or one column: reachable iff no wall sits between
        # S and E along the corridor.
        s_off = chunk.find(b"S")
        e_off = chunk.find(b"E")
        lo, hi = (s_off, e_off) if s_off < e_off else (e_off, s_off)
        if b"#" in chunk[lo:hi]:
            return -1
        step = 1 if nl < 0 else 2  # bytes per cell, LF included
        return (hi - lo) // step

    rows = chunk.split(b"\n")
    height = len(rows)
    stride = width + 2

    # Padded grid: a wall border all round, so cell - 1, cell + 1,
    # cell - stride and cell + stride are always inside the bytearray
    # and stepping off the real grid lands on a wall.  Joining the
    # rows with b"##" supplies each row's right pad and the next
    # row's left pad in one C-level pass.
    border = b"#" * stride
    grid = bytearray(border + b"#" + b"##".join(rows) + b"#" + border)

    start = grid.find(b"S")
    goal = grid.find(b"E")
    grid[start] = 1
    grid[goal] = 2

    front_s = [start]
    front_e = [goal]
    dist_s = 0
    dist_e = 0

    while front_s and front_e:
        if len(front_s) <= len(front_e):
            # Expand the S side one level: dist_s -> dist_s + 1.
            nxt = []
            append = nxt.append
            for cell in front_s:
                nb = cell - 1
                b = grid[nb]
                if b == 46:  # '.' unclaimed open cell
                    grid[nb] = 1
                    append(nb)
                elif b == 2:  # claimed from E: the frontiers meet
                    return dist_s + 1 + dist_e
                nb = cell + 1
                b = grid[nb]
                if b == 46:
                    grid[nb] = 1
                    append(nb)
                elif b == 2:
                    return dist_s + 1 + dist_e
                nb = cell - stride
                b = grid[nb]
                if b == 46:
                    grid[nb] = 1
                    append(nb)
                elif b == 2:
                    return dist_s + 1 + dist_e
                nb = cell + stride
                b = grid[nb]
                if b == 46:
                    grid[nb] = 1
                    append(nb)
                elif b == 2:
                    return dist_s + 1 + dist_e
            front_s = nxt
            dist_s += 1
        else:
            # Expand the E side one level: dist_e -> dist_e + 1.
            nxt = []
            append = nxt.append
            for cell in front_e:
                nb = cell - 1
                b = grid[nb]
                if b == 46:  # '.' unclaimed open cell
                    grid[nb] = 2
                    append(nb)
                elif b == 1:  # claimed from S: the frontiers meet
                    return dist_s + 1 + dist_e
                nb = cell + 1
                b = grid[nb]
                if b == 46:
                    grid[nb] = 2
                    append(nb)
                elif b == 1:
                    return dist_s + 1 + dist_e
                nb = cell - stride
                b = grid[nb]
                if b == 46:
                    grid[nb] = 2
                    append(nb)
                elif b == 1:
                    return dist_s + 1 + dist_e
                nb = cell + stride
                b = grid[nb]
                if b == 46:
                    grid[nb] = 2
                    append(nb)
                elif b == 1:
                    return dist_s + 1 + dist_e
            front_e = nxt
            dist_e += 1

    return -1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(input_dir, name), "rb") as fh:
        data = fh.read()

    answers = []
    for chunk in data.split(b"\n\n"):
        chunk = chunk.strip(b"\n")
        if chunk:
            answers.append(str(solve_maze(chunk)))

    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()

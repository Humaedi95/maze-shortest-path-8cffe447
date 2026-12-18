# Maze Shortest-Path Solver

![Bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)
![Rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Humaedi95/maze-shortest-path-8cffe447/rank.svg)
![Reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Humaedi95/maze-shortest-path-8cffe447/reward.svg)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

## What it does

`main.py` (Python 3.13, standard library only) reads the single `.in`
file in the input directory (`MAKEFUN_INPUT_DIR`, falling back to
`/input`). The file holds one or more mazes separated by a blank line;
each maze is a rectangular grid of `#` walls, `.` open cells, one `S`
and one `E`. For every maze it writes one line to the matching `.out`
file in the output directory (`MAKEFUN_OUTPUT_DIR`, falling back to
`/output`): the number of moves in a shortest 4-directional path from
`S` to `E`, or `-1` when `E` cannot be reached.

## How it works

Bidirectional breadth-first search, one whole level at a time, always
expanding the smaller frontier. Each maze is copied into a `bytearray`
padded with a one-cell wall border, so neighbour lookups need no
bounds checks and can never wrap around an edge. Cells claimed from
`S` are marked with byte 1 and cells claimed from `E` with byte 2,
overwriting the `.` that was there. When expanding a level touches a
cell claimed by the other side, that cell belongs to the other side's
current frontier, so the answer is `dist_s + 1 + dist_e`; expanding
level by level from both ends keeps that first meeting optimal.

Two shortcuts skip the search where the answer is immediate: a maze
with no walls is answered by the Manhattan distance, and a single row
or column is a corridor that is either blocked by a wall between `S`
and `E` or a straight walk.

## License

MIT — see [LICENSE](LICENSE).

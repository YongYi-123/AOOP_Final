"""Data for the algorithm figures, produced by calling the repository's real solver functions."""
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)


def bfs_field():
    from neon_cat_maze.pathing import distance_field
    rows = ["#######",
            "#...#.#",
            "#.#...#",
            "#.#.#.#",
            "#######"]

    class FakeMaze:
        name = "slide-demo"

        def neighbours(self, tile):
            x, y = tile
            for k, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                nx, ny = x + dx, y + dy
                if rows[ny][nx] != "#":
                    yield k, (nx, ny)
    target = (1, 1)
    return rows, target, distance_field(FakeMaze(), target)


def territory(size=5):
    from cat_territory.solver import TerritorySolver
    rng = random.Random(7)
    for _ in range(4000):
        cols = list(range(size))
        rng.shuffle(cols)
        if any(abs(cols[i] - cols[i + 1]) <= 1 for i in range(size - 1)):
            continue
        regions = [[-1] * size for _ in range(size)]
        for r, c in enumerate(cols):
            regions[r][c] = r
        free = [(r, c) for r in range(size) for c in range(size) if regions[r][c] < 0]
        while free:
            rng.shuffle(free)
            for r, c in list(free):
                nb = [regions[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= r + dr < size and 0 <= c + dc < size and regions[r + dr][c + dc] >= 0]
                if nb:
                    regions[r][c] = rng.choice(nb)
                    free.remove((r, c))
        sols = TerritorySolver.solutions(regions, limit=2)
        if len(sols) == 1:
            return regions, sols[0]
    raise RuntimeError("no unique 5x5 puzzle found")


def sokoban():
    from puzzle_maze.solver import solve_boxes
    tiles = ["########",
             "#...#..#",
             "#......#",
             "#.#....#",
             "########"]
    room = {"tiles": tiles, "spawn": (1, 3),
            "objects": [{"type": "box", "id": "b", "pos": (3, 2)}, {"type": "plate", "id": "p", "pos": (6, 1)}]}
    return tiles, room, solve_boxes(room)


if __name__ == "__main__":
    rows, t, f = bfs_field()
    print(len(f), max(f.values()))
    print(territory())
    print(sokoban()[2])

import random

from config import BrickDirection, Building, Brick, MY_DIRECTIONS, DIMENSION
from builders.examples.greedy_builder.greedy_helpers import (
    create_first_brick,
    touching_bricks,
)


def brick_cells(brick: Brick, dimension: int):
    root = brick[:dimension]
    size = brick[dimension:]

    return [
        (x, y, z)
        for x in range(root[0], root[0] + size[0])
        for y in range(root[1], root[1] + size[1])
        for z in range(root[2], root[2] + size[2])
    ]


def greedy_builder_modified(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    first = create_first_brick(directions, dimension)
    building = {first}
    occupied_cells = set(brick_cells(first, dimension))

    candidates = touching_bricks(first, dimension, directions)
    candidates.discard(first)

    candidate_by_cell = {}
    connectivity = {}
    candidates_by_score = {}

    for candidate in candidates:
        connectivity[candidate] = 1
        candidates_by_score.setdefault(1, set()).add(candidate)

        for cell in brick_cells(candidate, dimension):
            candidate_by_cell.setdefault(cell, set()).add(candidate)

    highest_score = 1

    while len(building) < number_of_bricks and candidates:

        best = candidates_by_score[highest_score]
        new_brick = random.choice(tuple(best))
        new_cells = brick_cells(new_brick, dimension)

        # Find candidates that overlap the new brick.
        remove = set()
        for cell in new_cells:
            remove.update(candidate_by_cell.get(cell, set()))

        # Remove invalid candidates.
        for candidate in remove:
            score = connectivity.pop(candidate, None)

            if score is not None:
                candidates.discard(candidate)
                candidates_by_score[score].discard(candidate)

                for cell in brick_cells(candidate, dimension):
                    cell_candidates = candidate_by_cell.get(cell)
                    if cell_candidates:
                        cell_candidates.discard(candidate)
                        if not cell_candidates:
                            del candidate_by_cell[cell]

        building.add(new_brick)
        occupied_cells.update(new_cells)
        candidates.discard(new_brick)
        connectivity.pop(new_brick, None)
        candidates_by_score[highest_score].discard(new_brick)

        # Add/update candidates touching the new brick.
        for candidate in touching_bricks(
                new_brick, dimension, directions):

            if candidate in building:
                continue

            cells = brick_cells(candidate, dimension)

            if any(cell in occupied_cells for cell in cells):
                continue

            if candidate in candidates:
                old_score = connectivity[candidate]
                new_score = old_score + 1

                connectivity[candidate] = new_score
                candidates_by_score[old_score].discard(candidate)
                candidates_by_score.setdefault(new_score, set()).add(candidate)

                if new_score > highest_score:
                    highest_score = new_score

            else:
                candidates.add(candidate)
                connectivity[candidate] = 1
                candidates_by_score.setdefault(1, set()).add(candidate)

            for cell in cells:
                candidate_by_cell.setdefault(cell, set()).add(candidate)

        # Move down if the previous highest bucket became empty.
        while (
            highest_score > 0
            and not candidates_by_score.get(highest_score)
        ):
            highest_score -= 1

    return building

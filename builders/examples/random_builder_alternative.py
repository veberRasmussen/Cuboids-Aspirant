import random
import itertools
from config import BrickDirection, Building, OVERLAPPING, MY_DIRECTIONS, DIMENSION
from common.bricks.touch_type import touch_type


def random_builder_alternative(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 4,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    """Build random non-overlapping bricks, growing the grid when necessary."""

    building: Building = set()
    directions_list = list(directions)
    attempts_before_resize = max(number_of_bricks * 5, 100)

    if number_of_bricks < 0:
        raise ValueError("number_of_bricks must not be negative")
    if grid_size < 1:
        raise ValueError("grid_size must be at least 1")
    if not directions_list:
        raise ValueError("directions must not be empty")

    attempts = 0
    # occupancy: set of unit cells occupied by placed bricks (tuples of ints)
    occupancy = set()

    def occupied_cells(b: Building):
        """Yield unit-cell coordinates occupied by brick b."""
        starts = b[:dimension]
        extents = b[dimension:]
        ranges = [range(starts[i], starts[i] + extents[i]) for i in range(dimension)]
        for cell in itertools.product(*ranges):
            yield cell

    while len(building) < number_of_bricks:
        attempts += 1
        if attempts >= attempts_before_resize:
            grid_size += 1
            attempts = 0

        root = (random.randint(0, grid_size - 1),random.randint(0, grid_size - 1),random.randint(0, grid_size - 1))
        direction = random.choice(directions_list)
        brick = root + direction

        # Fast overlap check using occupied unit cells (O(k) per check, k = brick volume)
        candidate_cells = tuple(occupied_cells(brick))
        overlaps = any(c in occupancy for c in candidate_cells)

        if not overlaps:
            building.add(brick)
            occupancy.update(candidate_cells)

    return building
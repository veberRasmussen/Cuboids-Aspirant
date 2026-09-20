import random
from config import BrickDirection, Building, OVERLAPPING, MY_DIRECTIONS, DIMENSION
from common.bricks.touch_type import touch_type


def random_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    building: Building = set()
    directions_list = list(directions)

    current_grid_size = grid_size
    failed_attempts = 0

    while len(building) < number_of_bricks:

        root = tuple(
            random.randint(0, current_grid_size - 1)
            for _ in range(dimension)
        )

        direction = random.choice(directions_list)
        brick = root + direction

        overlaps = any(
            touch_type(brick, existing) == OVERLAPPING
            for existing in building
        )

        if not overlaps:
            building.add(brick)
            failed_attempts = 0
        else:
            failed_attempts += 1

        # If placement is becoming difficult, enlarge the grid.
        if failed_attempts >= 100:
            current_grid_size += 1
            failed_attempts = 0

    return building
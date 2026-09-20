import random

from config import (
    BrickDirection,
    Building,
    MY_DIRECTIONS,
    DIMENSION,
)

from common.bricks.touching_bricks import touching_bricks
from common.bricks.touch_type import touch_type
from config import OVERLAPPING


def random_builder(
        number_of_bricks: int,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    building: Building = set()
    directions_list = list(directions)

    # ------------------------------------------------------------
    # Start with one brick
    # ------------------------------------------------------------

    first_root = tuple(0 for _ in range(dimension))
    first_direction = random.choice(directions_list)
    first_brick = first_root + first_direction

    building.add(first_brick)

    # ------------------------------------------------------------
    # Keep adding bricks until we reach the requested size
    # ------------------------------------------------------------

    failed_attempts = 0
    max_failed_attempts = max(100, number_of_bricks * 5)

    while len(building) < number_of_bricks:

        # Pick a random existing brick
        existing_brick = random.choice(list(building))

        # Find positions that can touch that brick
        candidates = touching_bricks(
            brick=existing_brick,
            dimension=dimension,
            directions=directions
        )

        # Only consider candidates that aren't already in the building
        candidates = [
            candidate
            for candidate in candidates
            if candidate not in building
        ]

        if not candidates:
            failed_attempts += 1

            if failed_attempts >= max_failed_attempts:
                break

            continue

        # Try a random candidate
        brick = random.choice(candidates)

        # Make sure it doesn't overlap another brick
        overlaps = any(
            touch_type(
                brick,
                existing,
                dimension=dimension
            ) == OVERLAPPING
            for existing in building
        )

        if overlaps:
            failed_attempts += 1
            continue

        # --------------------------------------------------------
        # Add the brick
        # --------------------------------------------------------

        building.add(brick)
        failed_attempts = 0

    return building
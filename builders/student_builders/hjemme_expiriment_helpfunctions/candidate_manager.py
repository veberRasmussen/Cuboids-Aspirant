from config import (
    Brick,
    Building,
    BrickDirection,
    DIMENSION,
    OVERLAPPING,
)

from common.bricks.touching_bricks import touching_bricks
from common.bricks.touch_type import touch_type


def create_initial_candidates(
        building: Building,
        directions: set[BrickDirection],
        dimension: int = DIMENSION
) -> dict[Brick, set[Brick]]:
    """
    Create the initial candidate dictionary.

    Each candidate is mapped to the existing bricks
    that it touches.
    """

    candidates: dict[Brick, set[Brick]] = {}

    for brick in building:

        new_candidates = touching_bricks(
            brick=brick,
            dimension=dimension,
            directions=directions
        )

        for candidate in new_candidates:

            if candidate not in candidates:
                candidates[candidate] = set()

            candidates[candidate].add(brick)

    return candidates


def update_candidates(
        candidates: dict[Brick, set[Brick]],
        new_brick: Brick,
        directions: set[BrickDirection],
        dimension: int = DIMENSION
) -> None:
    """
    Update the candidate dictionary after adding a new brick.

    - Remove the new brick itself if it was already a candidate.
    - Remove candidates that now overlap the new brick.
    - Generate new candidates around the new brick.
    """

    # The brick we just placed cannot itself be a candidate anymore.
    candidates.pop(new_brick, None)

    # Remove old candidates that now overlap the new brick.
    illegal_candidates = []

    for candidate in candidates:

        if touch_type(
                candidate,
                new_brick,
                dimension=dimension
        ) == OVERLAPPING:

            illegal_candidates.append(candidate)

    for candidate in illegal_candidates:
        candidates.pop(candidate)

    # Generate candidates around the newly added brick.
    new_candidates = touching_bricks(
        brick=new_brick,
        dimension=dimension,
        directions=directions
    )

    for candidate in new_candidates:

        # The candidate might already exist.
        if candidate not in candidates:
            candidates[candidate] = set()

        candidates[candidate].add(new_brick)
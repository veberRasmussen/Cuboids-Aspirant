from config import (
    Brick,
    Building,
    BrickDirection,
    DIMENSION,
)

from common.bricks.touching_bricks import touching_bricks


def get_candidates(
        building: Building,
        directions: set[BrickDirection],
        dimension: int = DIMENSION
) -> set[Brick]:
    """
    Find all bricks that could touch the current building.
    """

    candidates: set[Brick] = set()

    for brick in building:
        candidates.update(
            touching_bricks(
                brick=brick,
                dimension=dimension,
                directions=directions
            )
        )

    return candidates
from config import Brick, Building, DIMENSION, OVERLAPPING
from common.bricks.touch_type import touch_type


def is_legal(
        candidate: Brick,
        building: Building,
        dimension: int = DIMENSION
) -> bool:
    """
    Check whether a candidate overlaps any brick
    already in the building.
    """

    return not any(
        touch_type(
            candidate,
            brick,
            dimension=dimension
        ) == OVERLAPPING
        for brick in building
    )


def get_legal_candidates(
        candidates: dict[Brick, set[Brick]],
        building: Building,
        dimension: int = DIMENSION
) -> dict[Brick, set[Brick]]:
    """
    Keep only candidates that do not overlap
    any existing brick.
    """

    return {
        candidate: neighbours
        for candidate, neighbours in candidates.items()
        if is_legal(
            candidate,
            building,
            dimension
        )
    }
from config import (
    Brick,
    Building,
    DIMENSION,
    OVERLAPPING,
)

from common.bricks.touch_type import touch_type


def is_legal(
        candidate: Brick,
        building: Building,
        dimension: int = DIMENSION
) -> bool:
    """
    Check whether a candidate overlaps
    any existing brick.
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
        candidates: set[Brick],
        building: Building,
        dimension: int = DIMENSION
) -> set[Brick]:
    """
    Return only candidates that do not overlap
    the existing building.
    """

    return {
        candidate
        for candidate in candidates
        if is_legal(
            candidate,
            building,
            dimension
        )
    }
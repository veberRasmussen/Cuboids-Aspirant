from config import Brick, Building, BrickDirection, DIMENSION
from common.bricks.touching_bricks import touching_bricks


def get_candidate_neighbours(
        building: Building,
        directions: set[BrickDirection],
        dimension: int = DIMENSION
) -> dict[Brick, set[Brick]]:
    """
    Generate all candidate bricks.

    For every candidate, store the existing bricks
    that generated it.
    """

    candidate_neighbours: dict[Brick, set[Brick]] = {}

    for existing_brick in building:

        candidates = touching_bricks(
            brick=existing_brick,
            dimension=dimension,
            directions=directions
        )

        for candidate in candidates:

            if candidate not in candidate_neighbours:
                candidate_neighbours[candidate] = set()

            candidate_neighbours[candidate].add(
                existing_brick
            )

    return candidate_neighbours
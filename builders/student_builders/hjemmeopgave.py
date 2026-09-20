import random

from config import (
    BrickDirection,
    Building,
    Brick,
    MY_DIRECTIONS,
    DIMENSION,
    OVERLAPPING,
)

from common.bricks.touch_type import touch_type
from common.bricks.touching_bricks import touching_bricks

from builders.examples.greedy_builder.greedy_helpers import (
    create_first_brick,
)


def get_brick_buckets(
        brick: Brick,
        dimension: int
) -> set[tuple[int, ...]]:
    """
    Return the grid buckets occupied by a brick.

    The bucket coordinates are based on the integer coordinate
    range covered by the brick.
    """

    root = brick[:dimension]
    extent = brick[dimension:]

    ranges = [
        range(
            root[i],
            root[i] + extent[i]
        )
        for i in range(dimension)
    ]

    import itertools

    return set(itertools.product(*ranges))


def add_brick_to_hash_map(
        brick: Brick,
        brick_map: dict[tuple[int, ...], set[Brick]],
        dimension: int
) -> None:
    """
    Add a brick to every spatial bucket it occupies.
    """

    buckets = get_brick_buckets(
        brick,
        dimension
    )

    for bucket in buckets:
        if bucket not in brick_map:
            brick_map[bucket] = set()

        brick_map[bucket].add(brick)


def get_possible_overlaps(
        candidate: Brick,
        brick_map: dict[tuple[int, ...], set[Brick]],
        dimension: int
) -> set[Brick]:
    """
    Get only bricks located in the same spatial buckets
    as the candidate.
    """

    possible_overlaps: set[Brick] = set()

    candidate_buckets = get_brick_buckets(
        candidate,
        dimension
    )

    for bucket in candidate_buckets:
        if bucket in brick_map:
            possible_overlaps.update(
                brick_map[bucket]
            )

    return possible_overlaps


def is_legal_fast(
        candidate: Brick,
        brick_map: dict[tuple[int, ...], set[Brick]],
        dimension: int
) -> bool:
    """
    Check whether a candidate overlaps an existing brick.

    The hash map reduces the number of bricks that need to be
    checked. The final check still uses touch_type(), so the
    exact overlap definition from the project is preserved.
    """

    possible_overlaps = get_possible_overlaps(
        candidate,
        brick_map,
        dimension
    )

    return not any(
        touch_type(
            candidate,
            existing,
            dimension=dimension
        ) == OVERLAPPING
        for existing in possible_overlaps
    )


def get_candidates_with_connectivity(
        building: Building,
        directions: set[BrickDirection],
        dimension: int
) -> dict[Brick, int]:
    """
    Generate all candidate bricks and count how many existing
    bricks each candidate touches.
    """

    candidate_connectivity: dict[Brick, int] = {}

    for existing_brick in building:

        candidates = touching_bricks(
            brick=existing_brick,
            dimension=dimension,
            directions=directions
        )

        for candidate in candidates:

            candidate_connectivity[candidate] = (
                candidate_connectivity.get(candidate, 0) + 1
            )

    return candidate_connectivity


def greedy_builder(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    """
    Greedy builder with:

    - spatial hash-map overlap checking
    - high-connectivity prioritization
    - random tie-breaking
    """

    # Create the first brick.
    first_brick = create_first_brick(
        directions,
        dimension
    )

    building: Building = {first_brick}

    # --------------------------------------------------
    # Create spatial hash map
    # --------------------------------------------------

    brick_map: dict[
        tuple[int, ...],
        set[Brick]
    ] = {}

    add_brick_to_hash_map(
        first_brick,
        brick_map,
        dimension
    )

    # --------------------------------------------------
    # Build the building
    # --------------------------------------------------

    while len(building) < number_of_bricks:

        # Find all possible candidates and their connectivity.
        candidate_connectivity = get_candidates_with_connectivity(
            building,
            directions,
            dimension
        )

        # Remove candidates that overlap.
        legal_candidates = {
            candidate: connectivity
            for candidate, connectivity
            in candidate_connectivity.items()
            if is_legal_fast(
                candidate,
                brick_map,
                dimension
            )
        }

        # Stop if no legal position exists.
        if not legal_candidates:
            break

        # Find highest connectivity.
        max_connectivity = max(
            legal_candidates.values()
        )

        # Keep only candidates with maximum connectivity.
        best_candidates = [
            candidate
            for candidate, connectivity
            in legal_candidates.items()
            if connectivity == max_connectivity
        ]

        # Random tie-breaking.
        chosen_brick = random.choice(
            best_candidates
        )

        # Add the brick.
        building.add(chosen_brick)

        # Add it to the spatial hash map.
        add_brick_to_hash_map(
            chosen_brick,
            brick_map,
            dimension
        )

    return building
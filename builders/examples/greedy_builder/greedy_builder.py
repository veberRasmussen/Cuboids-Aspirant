import itertools
import math
import random
import time

from config import (
    BrickDirection,
    Building,
    Brick,
    MY_DIRECTIONS,
    DIMENSION,
)

from builders.examples.greedy_builder.greedy_helpers import (
    create_first_brick,
)

from common.bricks.touching_bricks import touching_bricks

from common.coloring_engine.satisfiability.colour_building import (
    colour_building,
)


# ============================================================
# SEARCH SETTINGS
# ============================================================

# More attempts are useful now that the construction is stochastic.
NUMBER_OF_BUILDING_ATTEMPTS = 10

# Multi-start DSATUR colouring for every building.
NUMBER_OF_COLOURING_ATTEMPTS = 10


# ============================================================
# GREEDY CONSTRUCTION SETTINGS
# ============================================================

DENSE_PHASE_RATIO = 0.15

MIN_CONTACTS_FOR_PRIORITY = 4

# Rather than choosing only among perfect ties, choose randomly
# from the best few candidates. This creates genuinely different
# buildings while keeping the local heuristic strong.
RANDOM_TOP_K = 5


# ============================================================
# GEOMETRY HELPERS
# ============================================================

def get_occupied_cells(
        brick: Brick,
        dimension: int
) -> tuple[tuple[int, ...], ...]:
    """Return all integer grid cells occupied by a brick."""

    root = brick[:dimension]
    size = brick[dimension:]

    ranges = [
        range(root[i], root[i] + size[i])
        for i in range(dimension)
    ]

    return tuple(itertools.product(*ranges))


def brick_overlaps_occupied(
        brick: Brick,
        occupied_cells: dict[tuple[int, ...], Brick],
        dimension: int
) -> bool:
    """Return True if brick overlaps an already occupied cell."""

    return any(
        cell in occupied_cells
        for cell in get_occupied_cells(brick, dimension)
    )


def remove_candidate(
        candidate: Brick,
        candidate_list: list[Brick],
        candidate_index: dict[Brick, int],
        candidate_contacts: dict[Brick, int]
) -> None:
    """Remove a candidate in O(1) using swap-with-last."""

    index = candidate_index.pop(candidate)
    candidate_contacts.pop(candidate, None)

    last_candidate = candidate_list[-1]

    if index != len(candidate_list) - 1:
        candidate_list[index] = last_candidate
        candidate_index[last_candidate] = index

    candidate_list.pop()


# ============================================================
# BOUNDING BOX
# ============================================================

def get_bounding_box(
        building_min: tuple[int, ...],
        building_max: tuple[int, ...],
        candidate: Brick,
        dimension: int
) -> tuple[int, ...]:
    """Return the bounding-box dimensions after adding candidate."""

    candidate_root = candidate[:dimension]
    candidate_size = candidate[dimension:]

    new_min = []
    new_max = []

    for i in range(dimension):
        candidate_min = candidate_root[i]
        candidate_max = candidate_root[i] + candidate_size[i]

        new_min.append(min(building_min[i], candidate_min))
        new_max.append(max(building_max[i], candidate_max))

    return tuple(
        new_max[i] - new_min[i]
        for i in range(dimension)
    )


def bounding_box_volume(
        building_min: tuple[int, ...],
        building_max: tuple[int, ...],
        candidate: Brick,
        dimension: int
) -> int:
    """Return the bounding-box volume after adding candidate."""

    return math.prod(
        get_bounding_box(
            building_min,
            building_max,
            candidate,
            dimension
        )
    )


# ============================================================
# FUTURE-CORE SCORING
# ============================================================

def future_core_potential(
        candidate: Brick,
        candidate_index: dict[Brick, int],
        candidate_contacts: dict[Brick, int],
        occupied_cells: dict[tuple[int, ...], Brick],
        dimension: int,
        directions: set[BrickDirection]
) -> tuple[int, int]:
    """
    Estimate how useful a candidate is for building a dense future core.

    Returns:
        (supported_future_candidates, future_candidates)

    A future candidate is ignored when it already overlaps the building.
    This avoids allowing stale candidates to distort the score.
    """

    supported_future_candidates = 0
    future_candidates = 0

    possible_future_candidates = touching_bricks(
        brick=candidate,
        dimension=dimension,
        directions=directions
    )

    for future_candidate in possible_future_candidates:

        if future_candidate not in candidate_index:
            continue

        if brick_overlaps_occupied(
                future_candidate,
                occupied_cells,
                dimension
        ):
            continue

        future_candidates += 1

        if candidate_contacts.get(future_candidate, 0) >= 2:
            supported_future_candidates += 1

    return supported_future_candidates, future_candidates


# ============================================================
# CANDIDATE RANKING
# ============================================================

def candidate_priority(
        candidate: Brick,
        candidate_contacts: dict[Brick, int],
        future_scores: dict[Brick, tuple[int, int]],
        candidate_volumes: dict[Brick, int],
        dense_phase: bool,
        well_connected: bool
) -> tuple[int, int, int, int]:
    """
    Return a lexicographic score for one candidate.

    Early/dense phase:
        1. current contacts
        2. future candidates with >=2 contacts
        3. total future candidates
        4. compactness

    Later + well connected:
        same ordering; once the core is dense, we want to keep feeding it.

    Later + low connectivity:
        1. compactness
        2. current contacts
        3. future supported candidates
        4. total future candidates
    """

    contacts = candidate_contacts[candidate]
    supported_future, future_count = future_scores[candidate]
    compactness = -candidate_volumes[candidate]

    if dense_phase or well_connected:
        return (
            contacts,
            supported_future,
            future_count,
            compactness,
        )

    return (
        compactness,
        contacts,
        supported_future,
        future_count,
    )


def choose_candidate(
        building: Building,
        candidate_list: list[Brick],
        candidate_index: dict[Brick, int],
        candidate_contacts: dict[Brick, int],
        candidate_volumes: dict[Brick, int],
        occupied_cells: dict[tuple[int, ...], Brick],
        dense_phase_end: int,
        directions: set[BrickDirection],
        dimension: int,
        rng: random.Random
) -> Brick:
    """Choose a strong candidate, with controlled stochastic exploration."""

    # Lazily discard stale candidates that have become invalid because a
    # newly added brick overlaps them.
    invalid = [
        candidate
        for candidate in candidate_list
        if brick_overlaps_occupied(
            candidate,
            occupied_cells,
            dimension
        )
    ]

    for candidate in invalid:
        remove_candidate(
            candidate,
            candidate_list,
            candidate_index,
            candidate_contacts
        )

    if not candidate_list:
        raise RuntimeError("No valid candidates remain.")

    future_scores = {}

    for candidate in candidate_list:
        future_scores[candidate] = future_core_potential(
            candidate=candidate,
            candidate_index=candidate_index,
            candidate_contacts=candidate_contacts,
            occupied_cells=occupied_cells,
            dimension=dimension,
            directions=directions
        )

    max_contacts = max(
        candidate_contacts[candidate]
        for candidate in candidate_list
    )

    well_connected = max_contacts >= MIN_CONTACTS_FOR_PRIORITY
    dense_phase = len(building) < dense_phase_end

    scored = [
        (
            candidate_priority(
                candidate=candidate,
                candidate_contacts=candidate_contacts,
                future_scores=future_scores,
                candidate_volumes=candidate_volumes,
                dense_phase=dense_phase,
                well_connected=well_connected
            ),
            candidate
        )
        for candidate in candidate_list
    ]

    scored.sort(
        key=lambda item: (item[0], repr(item[1])),
        reverse=True
    )

    top_k = max(1, min(RANDOM_TOP_K, len(scored)))

    # Never let a weak candidate from far down the ranking enter the pool.
    top_candidates = [
        candidate
        for _, candidate in scored[:top_k]
    ]

    return rng.choice(top_candidates)


# ============================================================
# BUILD ONE BUILDING
# ============================================================

def _build_single_building(
        number_of_bricks: int,
        directions: set[BrickDirection],
        dimension: int,
        rng: random.Random
) -> Building:
    """Build one stochastic greedy building."""

    dense_phase_end = max(
        2,
        math.ceil(number_of_bricks * DENSE_PHASE_RATIO)
    )

    building: set[Brick] = set()

    # cell -> brick occupying the cell
    occupied_cells: dict[tuple[int, ...], Brick] = {}

    candidate_list: list[Brick] = []
    candidate_index: dict[Brick, int] = {}
    candidate_contacts: dict[Brick, int] = {}

    first_brick = create_first_brick(
        directions,
        dimension
    )

    building.add(first_brick)

    for cell in get_occupied_cells(first_brick, dimension):
        occupied_cells[cell] = first_brick

    first_root = first_brick[:dimension]
    first_size = first_brick[dimension:]

    building_min = tuple(first_root)
    building_max = tuple(
        first_root[i] + first_size[i]
        for i in range(dimension)
    )

    initial_candidates = sorted(
        touching_bricks(
            brick=first_brick,
            dimension=dimension,
            directions=directions
        ),
        key=repr
    )

    for candidate in initial_candidates:
        if candidate in building:
            continue

        if brick_overlaps_occupied(
                candidate,
                occupied_cells,
                dimension
        ):
            continue

        candidate_index[candidate] = len(candidate_list)
        candidate_list.append(candidate)
        candidate_contacts[candidate] = 1

    while len(building) < number_of_bricks:

        if not candidate_list:
            break

        candidate_volumes = {
            candidate: bounding_box_volume(
                building_min,
                building_max,
                candidate,
                dimension
            )
            for candidate in candidate_list
        }

        try:
            candidate = choose_candidate(
                building=building,
                candidate_list=candidate_list,
                candidate_index=candidate_index,
                candidate_contacts=candidate_contacts,
                candidate_volumes=candidate_volumes,
                occupied_cells=occupied_cells,
                dense_phase_end=dense_phase_end,
                directions=directions,
                dimension=dimension,
                rng=rng
            )
        except RuntimeError:
            break

        if brick_overlaps_occupied(
                candidate,
                occupied_cells,
                dimension
        ):
            remove_candidate(
                candidate,
                candidate_list,
                candidate_index,
                candidate_contacts
            )
            continue

        building.add(candidate)

        remove_candidate(
            candidate,
            candidate_list,
            candidate_index,
            candidate_contacts
        )

        candidate_cells = get_occupied_cells(candidate, dimension)

        for cell in candidate_cells:
            occupied_cells[cell] = candidate

        candidate_root = candidate[:dimension]
        candidate_size = candidate[dimension:]

        new_min = []
        new_max = []

        for i in range(dimension):
            candidate_min = candidate_root[i]
            candidate_max = candidate_root[i] + candidate_size[i]

            new_min.append(
                min(building_min[i], candidate_min)
            )
            new_max.append(
                max(building_max[i], candidate_max)
            )

        building_min = tuple(new_min)
        building_max = tuple(new_max)

        # Update candidate contacts. Existing candidates gain one contact
        # whenever the newly added brick touches them.
        new_candidates = sorted(
            touching_bricks(
                brick=candidate,
                dimension=dimension,
                directions=directions
            ),
            key=repr
        )

        for new_candidate in new_candidates:

            if new_candidate in building:
                continue

            if new_candidate in candidate_index:
                candidate_contacts[new_candidate] += 1
                continue

            if brick_overlaps_occupied(
                    new_candidate,
                    occupied_cells,
                    dimension
            ):
                continue

            candidate_index[new_candidate] = len(candidate_list)
            candidate_list.append(new_candidate)
            candidate_contacts[new_candidate] = 1

    return building


# ============================================================
# EVALUATION
# ============================================================

def evaluate_building(
        building: Building,
        colouring_attempts: int,
        colouring_seed: int
) -> dict:
    """Evaluate one building using multi-start DSATUR colouring."""

    chromatic_estimate, _ = colour_building(
        building,
        number_of_attempts=colouring_attempts,
        seed=colouring_seed
    )

    return {
        "chromatic_estimate": chromatic_estimate,
    }


# ============================================================
# MAIN SEARCH
# ============================================================

def greedy_builder(
        number_of_bricks: int,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION,
        seed: int | None = None,
        number_of_attempts: int = NUMBER_OF_BUILDING_ATTEMPTS,
        colouring_attempts: int = NUMBER_OF_COLOURING_ATTEMPTS
) -> Building:
    """
    Search for a building with a high chromatic number.

    Search strategy:
        * stochastic greedy construction for diversity
        * multi-start DSATUR colouring

    The building with the highest colouring found is returned.
    """

    start_time = time.perf_counter()

    if number_of_attempts < 1:
        raise ValueError("number_of_attempts must be at least 1.")

    if colouring_attempts < 1:
        raise ValueError("colouring_attempts must be at least 1.")

    master_rng = random.Random(seed)

    best_building: Building | None = None
    best_chromatic_estimate = -1

    for attempt in range(1, number_of_attempts + 1):

        building_seed = master_rng.randrange(0, 2**63)
        colouring_seed = master_rng.randrange(0, 2**63)

        building_rng = random.Random(building_seed)

        building = _build_single_building(
            number_of_bricks=number_of_bricks,
            directions=directions,
            dimension=dimension,
            rng=building_rng
        )

        stats = evaluate_building(
            building=building,
            colouring_attempts=colouring_attempts,
            colouring_seed=colouring_seed
        )

        chromatic_estimate = stats["chromatic_estimate"]

        if chromatic_estimate > best_chromatic_estimate:
            best_chromatic_estimate = chromatic_estimate
            best_building = building

    if best_building is None:
        raise RuntimeError(
            "The greedy builder did not produce a building."
        )

    print(f"Building attempts: {number_of_attempts}")
    print(f"Colouring attempts per building: {colouring_attempts}")
    print(f"Best colouring found: {best_chromatic_estimate}")
    print(
        f"Total time: "
        f"{time.perf_counter() - start_time:.4f}s"
    )

    return best_building
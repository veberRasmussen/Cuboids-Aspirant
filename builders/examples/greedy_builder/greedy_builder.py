"""
Search for buildings whose contact graphs have a high chromatic number.

Main ideas:
    1. Build many different candidate buildings.
    2. Use a stochastic top-k greedy construction so the search does not
       repeatedly follow exactly the same local choices.
    3. Evaluate each building with:
           lower_bound = exact maximum clique size
           upper_bound = best multi-start DSATUR colouring found
       hence:
           lower_bound <= chi(G) <= upper_bound
    4. Keep a pool of the most promising unresolved buildings.
    5. At the end, run an exact DSATUR branch-and-bound chromatic search
       on that pool, subject to a time limit per finalist.

The function greedy_builder() keeps the same basic public API as the
original version and returns only the best Building.
"""

import itertools
import math
import random
import time

import networkx as nx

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

from common.graphs.graph_from_building import (
    graph_from_building,
)


# ============================================================
# SEARCH SETTINGS
# ============================================================

# More attempts are useful now that the construction is stochastic.
NUMBER_OF_BUILDING_ATTEMPTS = 10

# Multi-start DSATUR upper bound for every building.
NUMBER_OF_COLOURING_ATTEMPTS = 10

# Number of most-promising unresolved buildings to inspect with
# the exact branch-and-bound chromatic solver.
FINALIST_POOL_SIZE = round(NUMBER_OF_BUILDING_ATTEMPTS * 0.2)

# Maximum wall-clock time spent on ONE exact finalist.
# Set to None for no time limit.
EXACT_TIME_LIMIT_SECONDS = None


# ============================================================
# GREEDY CONSTRUCTION SETTINGS
# ============================================================

DENSE_PHASE_RATIO = 0.15

MIN_CONTACTS_FOR_PRIORITY = 4

# Rather than choosing only among perfect ties, choose randomly from
# the best few candidates. This creates genuinely different buildings
# while keeping the local heuristic strong.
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

    scored.sort(key=lambda item: (item[0], repr(item[1])), reverse=True)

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
# MAXIMUM CLIQUE LOWER BOUND
# ============================================================

def maximum_clique_size(graph) -> int:
    """Return the exact maximum clique size of a NetworkX graph."""

    if graph.number_of_nodes() == 0:
        return 0

    best = 0

    # NetworkX's Bron-Kerbosch implementation is exact. For the intended
    # graph sizes in this project (e.g. ~50 bricks), this is usually a useful
    # and much cheaper certificate than exact chromatic search.
    for clique in nx.find_cliques(graph):
        if len(clique) > best:
            best = len(clique)

    return best


# ============================================================
# EXACT DSATUR BRANCH-AND-BOUND
# ============================================================

def exact_chromatic_number(
        graph,
        lower_bound: int,
        upper_bound: int,
        time_limit_seconds: float | None = EXACT_TIME_LIMIT_SECONDS
) -> tuple[int, bool]:
    """
    Attempt to determine chi(G) exactly using DSATUR branch-and-bound.

    Returns:
        (best_upper_bound_found, exact)

    If the search finishes, the returned number is the exact chromatic
    number. If the time limit is reached, the returned number is still a
    valid upper bound, but exact=False.
    """

    if graph.number_of_nodes() == 0:
        return 0, True

    if lower_bound >= upper_bound:
        return upper_bound, True

    nodes = list(graph.nodes())
    adjacency = {
        node: set(graph.neighbors(node))
        for node in nodes
    }
    degrees = {
        node: len(adjacency[node])
        for node in nodes
    }

    colours: dict = {}
    best = upper_bound
    deadline = (
        None
        if time_limit_seconds is None
        else time.perf_counter() + time_limit_seconds
    )

    timed_out = False

    def choose_vertex() -> object:
        """DSATUR vertex selection."""

        uncoloured = [
            node
            for node in nodes
            if node not in colours
        ]

        def key(node):
            saturation = len({
                colours[neighbour]
                for neighbour in adjacency[node]
                if neighbour in colours
            })
            return saturation, degrees[node], repr(node)

        return max(uncoloured, key=key)

    def search(used_colours: int) -> None:
        nonlocal best, timed_out

        if timed_out:
            return

        if deadline is not None and time.perf_counter() >= deadline:
            timed_out = True
            return

        if not any(node not in colours for node in nodes):
            if used_colours < best:
                best = used_colours
            return

        # Any completion from this node uses at least used_colours colours.
        if used_colours >= best:
            return

        vertex = choose_vertex()

        forbidden = {
            colours[neighbour]
            for neighbour in adjacency[vertex]
            if neighbour in colours
        }

        # Try existing colours first. Colour labels are symmetric, so this
        # explores every relevant partition while avoiding duplicate labels.
        for colour in range(used_colours):
            if colour in forbidden:
                continue

            colours[vertex] = colour
            search(used_colours)
            del colours[vertex]

            if timed_out:
                return

        # Try introducing exactly one new colour. We never need to try two
        # different "new" labels because they are equivalent under colour
        # permutation.
        new_colour = used_colours

        if new_colour in forbidden:
            # This branch is only possible when all lower colour labels are
            # already represented in forbidden; using a new label is still
            # legal because it is not used by any neighbour.
            pass

        if used_colours + 1 < best:
            colours[vertex] = new_colour
            search(used_colours + 1)
            del colours[vertex]

    search(0)

    return best, not timed_out


# ============================================================
# EVALUATION
# ============================================================

def evaluate_building(
        building: Building,
        colouring_attempts: int,
        colouring_seed: int,
        exact_time_limit_seconds: float | None
) -> dict:
    """Evaluate one building and return useful search statistics."""

    graph = graph_from_building(building)

    lower_bound = maximum_clique_size(graph)

    upper_bound, _ = colour_building(
        building,
        number_of_attempts=colouring_attempts,
        seed=colouring_seed
    )

    exact_number = None
    exact = False

    # A matching clique and colouring bound already proves chi exactly.
    if lower_bound == upper_bound:
        exact_number = lower_bound
        exact = True

    # For unresolved graphs, exact solving is intentionally deferred to the
    # finalist pool. This keeps the main stochastic search fast.
    return {
        "graph": graph,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "exact_number": exact_number,
        "exact": exact,
        "exact_time_limit_seconds": exact_time_limit_seconds,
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
        * exact maximum clique lower bound
        * multi-start DSATUR upper bound
        * exact DSATUR chromatic search on finalists

    The final building is selected from the strongest candidates after the
    exact finalist phase. If a finalist times out, its returned value is
    treated only as an upper bound; no unsupported exact claim is made.
    """

    start_time = time.perf_counter()

    if number_of_attempts < 1:
        raise ValueError("number_of_attempts must be at least 1.")

    if colouring_attempts < 1:
        raise ValueError("colouring_attempts must be at least 1.")

    master_rng = random.Random(seed)

    # Top candidates according to potential. Store a bounded pool rather
    # than every building, because a building is a set of bricks and can be
    # relatively large.
    finalists: list[dict] = []

    best_promising_building: Building | None = None
    best_promising_key = None
    best_promising_stats: dict | None = None

    confirmed_best_building: Building | None = None
    confirmed_best_chromatic = -1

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
            colouring_seed=colouring_seed,
            exact_time_limit_seconds=EXACT_TIME_LIMIT_SECONDS
        )

        lower_bound = stats["lower_bound"]
        upper_bound = stats["upper_bound"]

        # Higher upper bound means more room for a high chi. Higher lower
        # bound is the stronger certificate; the gap is used as a tie-break.
        promising_key = (
            upper_bound,
            lower_bound,
            -(upper_bound - lower_bound),
        )

        is_new_promising = (
            best_promising_key is None
            or promising_key > best_promising_key
        )

        if is_new_promising:
            best_promising_key = promising_key
            best_promising_building = building
            best_promising_stats = stats

        if stats["exact"]:
            exact_number = stats["exact_number"]

            if exact_number > confirmed_best_chromatic:
                confirmed_best_chromatic = exact_number
                confirmed_best_building = building

        # Keep candidates with high potential. A candidate with a high upper
        # bound is worth exact inspection even when its clique is smaller.
        finalist_entry = {
            "building": building,
            "stats": stats,
            "attempt": attempt,
            "building_seed": building_seed,
            "colouring_seed": colouring_seed,
        }

        finalists.append(finalist_entry)
        finalists.sort(
            key=lambda item: (
                item["stats"]["upper_bound"],
                item["stats"]["lower_bound"],
                -(
                    item["stats"]["upper_bound"]
                    - item["stats"]["lower_bound"]
                ),
            ),
            reverse=True
        )
        del finalists[FINALIST_POOL_SIZE:]

    # ========================================================
    # EXACT FINALIST PHASE
    # ========================================================

    exact_results = []

    for index, finalist in enumerate(finalists, start=1):

        building = finalist["building"]
        stats = finalist["stats"]

        lower_bound = stats["lower_bound"]
        upper_bound = stats["upper_bound"]

        # If this building cannot beat the best certified answer, there is no
        # reason to spend exact-search time on it.
        if upper_bound <= confirmed_best_chromatic:
            exact_results.append({
                **finalist,
                "exact_number": (
                    lower_bound
                    if lower_bound == upper_bound
                    else None
                ),
                "exact": lower_bound == upper_bound,
            })
            continue

        exact_number, exact = exact_chromatic_number(
            graph=stats["graph"],
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            time_limit_seconds=EXACT_TIME_LIMIT_SECONDS
        )

        finalist["stats"]["exact_number"] = (
            exact_number if exact else None
        )
        finalist["stats"]["exact"] = exact
        finalist["stats"]["exact_search_result"] = exact_number

        exact_results.append(finalist)

        if exact and exact_number > confirmed_best_chromatic:
            confirmed_best_chromatic = exact_number
            confirmed_best_building = building

    # ========================================================
    # CHOOSE FINAL BUILDING
    # ========================================================

    if confirmed_best_building is not None:
        best_building = confirmed_best_building
        final_status = "confirmed exact chromatic number"
        final_value = confirmed_best_chromatic
    elif exact_results:
        # No exact result was found, so return the most promising finalist.
        best_entry = max(
            exact_results,
            key=lambda item: (
                item["stats"]["upper_bound"],
                item["stats"]["lower_bound"],
                -(
                    item["stats"]["upper_bound"]
                    - item["stats"]["lower_bound"]
                ),
            )
        )
        best_building = best_entry["building"]
        final_status = "best unresolved upper bound"
        final_value = best_entry["stats"]["upper_bound"]
    elif best_promising_building is not None:
        best_building = best_promising_building
        final_status = "best unresolved upper bound"
        final_value = best_promising_stats["upper_bound"]
    else:
        raise RuntimeError(
            "The greedy builder did not produce a building."
        )

    # Re-evaluate the selected building so the printed final statistics are
    # directly tied to the returned object.
    final_graph = graph_from_building(best_building)
    final_lower = maximum_clique_size(final_graph)
    final_upper, _ = colour_building(
        best_building,
        number_of_attempts=colouring_attempts,
        seed=master_rng.randrange(0, 2**63)
    )

    final_exact = None

    if final_lower == final_upper:
        final_exact = final_lower

    print(f"Building attempts: {number_of_attempts}")
    print(f"Colouring attempts per building: {colouring_attempts}")

    if final_exact is not None:
        print(f"Final exact chromatic number: {final_exact}")
    else:
        print("Final exact chromatic number: not proven")

    print(f"Chromatic number: {final_value}")
    print(
        f"Total time: "
        f"{time.perf_counter() - start_time:.4f}s"
    )

    return best_building

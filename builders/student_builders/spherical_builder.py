from config import (
    Building,
    BrickDirection,
    MY_DIRECTIONS,
    DIMENSION,
)

from builders.examples.greedy_builder.greedy_helpers import (
    create_first_brick,
)

from builders.student_builders.spherical_helpfunctions.candidates import (
    get_candidates,
)

from builders.student_builders.spherical_helpfunctions.legality import (
    get_legal_candidates,
)

from builders.student_builders.spherical_helpfunctions.compactness import (
    choose_best_candidate,
)

from common.bricks.touching_bricks import touching_bricks


def spherical_builder(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    centre_brick = create_first_brick(
        directions,
        dimension
    )

    building: Building = {centre_brick}

    candidates = get_candidates(
        building,
        directions,
        dimension
    )

    while len(building) < number_of_bricks:

        legal_candidates = get_legal_candidates(
            candidates,
            building,
            dimension
        )

        if not legal_candidates:
            break

        chosen_brick = choose_best_candidate(
            candidates=legal_candidates,
            building=building,
            centre_brick=centre_brick,

            # HEURISTIC WEIGHTS
            compactness_weight=6.0,
            connectivity_weight=2.0,
            triangle_weight=1.0,

            dimension=dimension
        )

        building.add(chosen_brick)

        candidates.discard(chosen_brick)

        candidates.update(
            touching_bricks(
                brick=chosen_brick,
                dimension=dimension,
                directions=directions
            )
        )

    return building
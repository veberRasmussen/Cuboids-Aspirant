from config import (
    Building,
    BrickDirection,
    MY_DIRECTIONS,
    DIMENSION,
)

from builders.examples.greedy_builder.greedy_helpers import (
    create_first_brick,
)

from builders.student_builders.hjemme_expiriment_helpfunctions.candidate_manager import (
    create_initial_candidates,
    update_candidates,
)

from builders.student_builders.hjemme_expiriment_helpfunctions.legality import (
    get_legal_candidates,
)

from builders.student_builders.hjemme_expiriment_helpfunctions.candidate_selection import (
    choose_best_candidate,
)


def hjemme_builder(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    first_brick = create_first_brick(
        directions,
        dimension
    )

    building: Building = {first_brick}

    candidates = create_initial_candidates(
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
            legal_candidates,
            building,
            dimension
        )

        building.add(chosen_brick)

        update_candidates(
            candidates,
            chosen_brick,
            directions,
            dimension
        )

    return building
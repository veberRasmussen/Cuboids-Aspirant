import random
from config import BrickDirection, Building, Brick, MY_DIRECTIONS, DIMENSION
from McCain_support import (
    create_first_brick, get_all_candidates, get_legal_candidates, get_candidate_scores,
    get_best_candidate
)

def McCain_builder(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    """
    The McCain builder creates a list of candidate bricks,
    grading them on different parameters like, distance to center,
    number of neighbouring bricks, adjusting the value of each
    parameter based on what is needed. It then places the brick
    """

    building: list[Brick] = [create_first_brick(directions, dimension)]

    while len(building) < number_of_bricks:
        candidates = get_all_candidates(building, directions, dimension)
        legal_candidates = get_legal_candidates(candidates, building, dimension)
        candidate_scores = get_candidate_scores(legal_candidates)
        best_candidate = get_best_candidate(candidate_scores,legal_candidates)

        if not legal_candidates:
            break  # no legal candidate found, stop early

        building.append(best_candidate)

    return set(building)
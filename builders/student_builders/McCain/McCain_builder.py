import random
from config import BrickDirection, Building, Brick, MY_DIRECTIONS, DIMENSION,TOUCHING
from builders.student_builders.McCain.McCain_support import (
    create_first_brick, get_all_candidates, get_legal_candidates, get_candidate_scores,
    get_best_candidate, DEFAULT_WEIGHTS as weights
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
    print(f"McCain weights: {weights}")

    building: list[Brick] = [create_first_brick(directions, dimension)]

    while len(building) < number_of_bricks:

        candidates = get_all_candidates(building, directions, dimension)
        legal_candidates = get_legal_candidates(candidates, building, dimension)
        if not legal_candidates:
            break  # no legal candidate found, stop early
        candidate_scores = get_candidate_scores(legal_candidates,building, dimension)
        best_candidate = get_best_candidate(candidate_scores,legal_candidates)



        building.append(best_candidate)

    return set(building)
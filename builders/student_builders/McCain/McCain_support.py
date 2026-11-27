import random
import itertools
from config import Brick, Building, BrickDirection
from common.bricks.touch_type import touch_type
from common.bricks.touching_bricks import touching_bricks
from config import OVERLAPPING
from config import TOUCHING

DEFAULT_WEIGHTS = {
    "valence": 1,
    "distance": 1,
    "clique": 1
}

def create_first_brick(directions: set[BrickDirection], dimension: int) -> Brick:
    """Create a single starting brick at the origin, with a random direction."""
    first_root = (0,)*dimension
    return first_root + random.choice(list(directions))


def get_all_candidates(
        building: list[Brick],
        directions: set[BrickDirection],
        dimension: int
) -> set[Brick]:
    """Gather every candidate position touching any brick currently in the building."""
    candidates: set[Brick] = set()
    for existing_brick in building:
        candidates |= touching_bricks(brick=existing_brick, dimension=dimension, directions=directions)
    return candidates


def is_legal(candidate: Brick, building: list[Brick], dimension: int) -> bool:
    """Check whether a candidate brick overlaps with any brick already in the building."""
    return not any(
        touch_type(candidate, existing_brick, dimension=dimension) == OVERLAPPING
        for existing_brick in building
    )


def get_legal_candidates(
        candidates: set[Brick],
        building: list[Brick],
        dimension: int
) -> list[Brick]:
    """Filter a set of candidates down to only those that don't overlap the building."""
    return [candidate for candidate in candidates if is_legal(candidate, building, dimension=dimension)]

def get_number_of_neighbours(candidate, building: list[Brick], dimension: int):
    count = 0
    for existing_brick in building:
        if touch_type(candidate, existing_brick, dimension=dimension)==TOUCHING:
            count += 1
    return count

def get_distance_from_center(candidate: Brick, dimension: int):
    distance_from_center = 0
    candidate_root = candidate[:dimension]
    for root_value in candidate_root:
        distance_from_center += abs(root_value)
    return distance_from_center

def get_neighbours(candidate, building: list[Brick], dimension: int):
    neighbours = []
    for existing_brick in building:
        if touch_type(candidate, existing_brick, dimension=dimension)==TOUCHING:
            neighbours.append(existing_brick)
    return neighbours

def get_clique_score(candidate, building, dimension):
    neighbours = get_neighbours(candidate, building, dimension)
    clique_count = 0
    for brick_a, brick_b in itertools.combinations(neighbours, 2):
        if touch_type(brick_a, brick_b, dimension=dimension)==TOUCHING:
            clique_count += 1
    return clique_count

def get_candidate_scores(legal_candidates,building: list[Brick],dimension: int,weights=DEFAULT_WEIGHTS):
    candidate_scores = {}
    for candidate in legal_candidates:
        neighbours = get_number_of_neighbours(candidate, building, dimension=dimension)
        distance = get_distance_from_center(candidate, dimension)
        clique_count = get_clique_score(candidate, building, dimension)
        score = (weights["valence"]*neighbours
                 - weights["distance"]*distance
                 + weights["clique"]*clique_count)
        candidate_scores[candidate] = score
    return candidate_scores





def get_best_candidate(candidate_scores,legal_candidates):
    best_candidate = max(candidate_scores, key=candidate_scores.get)
    return best_candidate
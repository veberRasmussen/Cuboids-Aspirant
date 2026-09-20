import random

from config import Brick, Building, DIMENSION

from .triangles import count_triangles_from_neighbours


def calculate_candidate_score(
        candidate: Brick,
        building: Building,
        neighbours: set[Brick],
        connectivity_weight: float = 1.0,
        triangle_weight: float = 3.0,
        dimension: int = DIMENSION
) -> float:
    """
    Calculate the score of a candidate.

    The neighbours have already been calculated,
    so we do not need to search the building again.
    """

    connectivity = len(neighbours)

    triangles = count_triangles_from_neighbours(
        neighbours,
        dimension
    )

    return (
        connectivity_weight * connectivity
        + triangle_weight * triangles
    )


def choose_best_candidate(
        candidates: dict[Brick, set[Brick]],
        building: Building,
        dimension: int = DIMENSION
) -> Brick:
    """
    Choose randomly between candidates with the
    highest score.
    """

    scores = {
        candidate: calculate_candidate_score(
            candidate,
            building,
            neighbours,
            dimension=dimension
        )
        for candidate, neighbours in candidates.items()
    }

    max_score = max(scores.values())

    best_candidates = [
        candidate
        for candidate, score in scores.items()
        if score == max_score
    ]

    return random.choice(best_candidates)
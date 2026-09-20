import math
import random

from config import Brick, Building, DIMENSION, TOUCHING
from common.bricks.touch_type import touch_type


def brick_center(
        brick: Brick,
        dimension: int = DIMENSION
) -> tuple[float, ...]:
    root = brick[:dimension]
    direction = brick[dimension:]

    return tuple(
        root[i] + direction[i] / 2
        for i in range(dimension)
    )


def distance_between_centers(
        brick1: Brick,
        brick2: Brick,
        dimension: int = DIMENSION
) -> float:

    center1 = brick_center(brick1, dimension)
    center2 = brick_center(brick2, dimension)

    return math.sqrt(
        sum(
            (center1[i] - center2[i]) ** 2
            for i in range(dimension)
        )
    )


def calculate_candidate_score(
        candidate: Brick,
        building: Building,
        centre_brick: Brick,
        compactness_weight: float = 1.0,
        connectivity_weight: float = 2.0,
        triangle_weight: float = 5.0,
        dimension: int = DIMENSION
) -> float:

    # -------------------------
    # 1. COMPACTNESS
    # -------------------------

    distance = distance_between_centers(
        candidate,
        centre_brick,
        dimension
    )

    # Smaller distance = better.
    # Negative makes smaller distances produce
    # higher scores.
    compactness_score = -distance


    # -------------------------
    # 2. CONNECTIVITY
    # -------------------------

    touching_neighbours = []

    for brick in building:
        if touch_type(
                candidate,
                brick,
                dimension=dimension
        ) == TOUCHING:

            touching_neighbours.append(brick)

    connectivity_score = len(touching_neighbours)


    # -------------------------
    # 3. TRIANGLES
    # -------------------------

    triangle_score = 0

    for i in range(len(touching_neighbours)):
        for j in range(i + 1, len(touching_neighbours)):

            if touch_type(
                    touching_neighbours[i],
                    touching_neighbours[j],
                    dimension=dimension
            ) == TOUCHING:

                triangle_score += 1


    # -------------------------
    # FINAL SCORE
    # -------------------------

    return (
        compactness_weight * compactness_score
        + connectivity_weight * connectivity_score
        + triangle_weight * triangle_score
    )


def choose_best_candidate(
        candidates: set[Brick],
        building: Building,
        centre_brick: Brick,
        compactness_weight: float = 1.0,
        connectivity_weight: float = 2.0,
        triangle_weight: float = 5.0,
        dimension: int = DIMENSION
) -> Brick:

    scores = {
        candidate: calculate_candidate_score(
            candidate=candidate,
            building=building,
            centre_brick=centre_brick,
            compactness_weight=compactness_weight,
            connectivity_weight=connectivity_weight,
            triangle_weight=triangle_weight,
            dimension=dimension
        )
        for candidate in candidates
    }

    maximum_score = max(scores.values())

    best_candidates = [
        candidate
        for candidate, score in scores.items()
        if score == maximum_score
    ]

    return random.choice(best_candidates)
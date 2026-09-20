from config import Brick, Building, DIMENSION, TOUCHING
from common.bricks.touch_type import touch_type


def count_triangles_from_neighbours(
        neighbours: set[Brick],
        dimension: int = DIMENSION
) -> int:
    """
    Count how many pairs of neighbours touch each other.

    Every such pair creates a triangle when the candidate
    is added.
    """

    neighbours = list(neighbours)

    triangle_count = 0

    for i in range(len(neighbours)):
        for j in range(i + 1, len(neighbours)):

            if touch_type(
                    neighbours[i],
                    neighbours[j],
                    dimension=dimension
            ) == TOUCHING:

                triangle_count += 1

    return triangle_count
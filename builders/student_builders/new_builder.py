from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick


def naive_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    building: set[Brick] = set()
    my_direction = list(directions)[0]

    size = 1
    placed = 0

    while placed < number_of_bricks:

        # Build the new horizontal side
        for x in range(size):
            if placed >= number_of_bricks:
                break

            root = (
                x * my_direction[0],
                (size - 1) * my_direction[1],
                0
            )

            brick = root + my_direction
            building.add(brick)
            placed += 1

        # Build the new vertical side
        for y in range(size - 1):
            if placed >= number_of_bricks:
                break

            root = (
                (size - 1) * my_direction[0],
                y * my_direction[1],
                0
            )

            brick = root + my_direction
            building.add(brick)
            placed += 1

        size += 1

    return building
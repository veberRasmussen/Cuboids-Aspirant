from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick


def wall_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    building: set[Brick] = set()

    my_direction = list(directions)[0]

    brick_length = my_direction[0]
    brick_height = my_direction[2]

    brick_count = 0
    row = 0

    while brick_count < number_of_bricks:

        # Offset every other row
        offset = (brick_length // 2) if row % 2 == 1 else 0

        for column in range(grid_size):

            if brick_count >= number_of_bricks:
                break

            x = column * brick_length + offset
            z = row * brick_height

            root = (x, 0, z)
            brick = root + my_direction

            building.add(brick)
            brick_count += 1

        row += 1

    return building
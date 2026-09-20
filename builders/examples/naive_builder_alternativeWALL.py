

from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick


def naive_builder_alternativeWALL(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    building: set[Brick] = set()
    my_direction = list(directions)[0]
    for n in range(number_of_bricks):
        for i in range(number_of_bricks):
            root = (0,i*my_direction[2],n*my_direction[2])
            brick = root+my_direction
            building.add(brick)
    return building

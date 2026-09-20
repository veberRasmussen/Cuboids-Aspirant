from builders.examples.naive_builder import naive_builder
from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick


def naive_builder_modified(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION,


) -> Building:
    building: set[Brick] = set()
    my_direction = list(directions)[0]
    length = my_direction[1]
    bricks_per_row = (grid_size) // length
    for n in range(number_of_bricks):
        row, col = divmod(n, bricks_per_row)
        offset = (row % 2)*(length // 2)
        root = (0,col*length+offset,row)
        building.add(root+my_direction)
    return building


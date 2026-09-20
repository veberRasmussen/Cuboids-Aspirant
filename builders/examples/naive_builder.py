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
    bricks_per_row = 4
    number_of_rows = number_of_bricks // bricks_per_row
    brick_length = my_direction[0]
    brick_height = my_direction[2]
    for row in range(number_of_rows):
        row_offset = (row % 2)*(brick_length//2)
        for i in range(bricks_per_row):
                x = i * brick_length + row_offset
                z = row*brick_height
                root = (x,0,z)
                brick = root + my_direction
                building.add(brick)
    return building


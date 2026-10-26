from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick



def finite_inherited_colouring_builder(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:


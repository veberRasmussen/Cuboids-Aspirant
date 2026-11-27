from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION

#import of builders
# from builders.examples.naive_builder import naive_builder
# from builders.examples.random_builder import random_builder
# from builders.examples.greedy_builder.greedy_builder import greedy_builder as greedy_builder
from builders.examples.naive_builder import naive_builder as naive_builder
from builders.student_builders.McCain.McCain_builder import McCain_builder


# CHANGE THIS LINE TO SELECT WHICH BUILDER TO USE
ACTIVE_BUILDER = McCain_builder
"""
Options: 
    naive_builder, 
    random_builder,
    greedy_builder,
    McCain_builder,
"""

def create_building(
        number_of_bricks: int,
        number_random_bricks: int = 1,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    return ACTIVE_BUILDER(number_of_bricks,number_random_bricks, grid_size, directions, dimension)
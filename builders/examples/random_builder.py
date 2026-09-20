import random
from config import BrickDirection, Building, OVERLAPPING, MY_DIRECTIONS, DIMENSION
from common.bricks.touch_type import touch_type
from common.bricks.covered_cells import cells_covered_by
from common.buildings.extract_critical import extract_critical
from common.bricks.brick_connectivity import brick_connectivity
from common.bricks.touch_type import touch_type
from common.bricks.remove_lonely_bricks import remove_lonely_bricks

def random_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension:int = DIMENSION
) -> Building:

    building: Building = set()
    directions_list = list(directions)
    max_attempts = number_of_bricks * 5
    cells_occupied = set()

    max_outer = 100          # safety cap so it can't loop forever
    outer = 0
    while len(building) < number_of_bricks and outer < max_outer:
        outer += 1
        attempts = 0
        while attempts < max_attempts:
            attempts += 1
            if len(building) >= number_of_bricks:
                break

            root = (random.randint(0, grid_size - 1),random.randint(0, grid_size - 1),random.randint(0, grid_size - 1))
            direction = random.choice(directions_list)
            brick = root + direction

            new_cells = cells_covered_by(brick)

            if any(cell in cells_occupied for cell in new_cells):
                continue

            building.add(brick)
            cells_occupied.update(new_cells)

        remove_lonely_bricks(building)

        grid_size += 2       # grow so top-up has room

    return building
from LEGOcombinations.brick_connectivity import top_brick_connectivity
from common.bricks.touching_bricks import touching_bricks
from config import MY_DIRECTIONS
from LEGOcombinations.identical_buildings_detector import canonical_building_up_to_symmetry

brick = (0,0,0,4,2,1)

def bricks_on_top(brick):
    parallel_count = 0
    vinkelret_count = 0
    for brick_candidate in touching_bricks(brick,3,MY_DIRECTIONS):
        if top_brick_connectivity(brick_candidate,brick):
            if brick_candidate[3] == 4:
                parallel_count += 1
            else:
                vinkelret_count += 1
    top_bricks = (parallel_count, vinkelret_count)
    return top_bricks

def bricks_on_top_minus_copies(brick):
    unique_buildings = set()
    for brick_candidate in touching_bricks(brick,3,MY_DIRECTIONS):
        if top_brick_connectivity(brick_candidate,brick):
            building = {brick, brick_candidate}
            unique_buildings.add(canonical_building_up_to_symmetry(building))
    return len(unique_buildings)



print(bricks_on_top_minus_copies(brick))



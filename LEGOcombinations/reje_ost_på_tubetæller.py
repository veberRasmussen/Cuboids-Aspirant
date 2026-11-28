from LEGOcombinations.brick_connectivity import top_brick_connectivity
from common.bricks.touching_bricks import touching_bricks
from config import MY_DIRECTIONS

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
    brick_count = 0
    bricks_list = []
    for brick_candidate in touching_bricks(brick,3,MY_DIRECTIONS):
        if top_brick_connectivity(brick_candidate,brick):
            brick_count += 1
            bricks_list.append(brick_candidate)
    for brick_candidate in bricks_list:



print(bricks_on_top(brick))


from common.bricks.brick_connectivity import brick_connectivity

def remove_lonely_bricks(building,):
    lonely_bricks = {brick for brick in building if not brick_connectivity(brick,building)}
    return building - lonely_bricks


    return building


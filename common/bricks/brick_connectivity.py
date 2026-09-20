from common.bricks.touch_type import touch_type
from config import TOUCHING

def brick_connectivity(brick,building):
    for other in building:
        if other == brick:
            continue
        if touch_type(brick,other) == TOUCHING:
            return True
    return False

from LEGOcombinations.xy_brick_overlap import xy_brick_overlap

def brick_connectivity(brick1, brick2):
    if abs(brick1[2] - brick2[2])==1:
        if xy_brick_overlap(brick1, brick2):
            return True

def top_brick_connectivity(brick_top, brick_bottom):
    if brick_top[2] - brick_bottom[2]==1:
        if xy_brick_overlap(brick_top, brick_bottom):
            return True

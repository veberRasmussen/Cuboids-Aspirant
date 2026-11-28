

def xy_brick_overlap(brick1,brick2):
    if min(brick1[0]+brick1[3],brick2[0]+brick2[3])-max(brick1[0],brick2[0])>=1 and min(brick1[1]+brick1[4],brick2[1]+brick2[4])-max(brick1[1],brick2[1])>=1:
        return True
    else:
        return False


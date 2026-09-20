

def cells_covered_by(brick):
    x,y,z,dx,dy,dz = brick

    cells = set()

    for x_pos in range (x,x+dx):
        for y_pos in range (y,y+dy):
            for z_pos in range (z,z+dz):
                cells.add((x_pos,y_pos,z_pos))
    return cells

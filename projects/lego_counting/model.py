# Samme flade tuple som resten af repoet: x,y,z,dx,dy,dz.
Brick = tuple[int, int, int, int, int, int]
Building = tuple[Brick, ...]
DIRECTIONS = ((4, 2, 1), (2, 4, 1))

import random
from config import MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick

STEPS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def cells(brick):
    x, y, z, dx, dy, dz = brick
    resultat = set()                      # tom samling
    for i in range(dx):                   # hvert skridt i længden
        for j in range(dy):               # hvert skridt i bredden
            for k in range(dz):           # hvert skridt i højden
                resultat.add((x + i, y + j, z + k))
    return resultat


def inside_grid(brick, grid_size):
    return all(0 <= x < grid_size and 0 <= y < grid_size and 0 <= z < grid_size
               for x, y, z in cells(brick))


def brick_containing(cell, direction):
    """En mursten med den givne retning, der indeholder 'cell' et tilfældigt sted."""
    dx, dy, dz = direction
    i, j, k = random.randrange(dx), random.randrange(dy), random.randrange(dz)
    return (cell[0] - i, cell[1] - j, cell[2] - k) + tuple(direction)


def tbd_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    building: set[Brick] = set()
    occupied: set = set()              # alle celler, der allerede er fyldt
    my_direction = list(directions)

    # 1) første mursten
    while not building:
        cell = tuple(random.randrange(grid_size) for _ in range(3))
        brick = brick_containing(cell, random.choice(my_direction))
        if inside_grid(brick, grid_size):
            building.add(brick)
            occupied |= cells(brick)

    # 2) lad bygningen vokse
    attempts = 0
    while len(building) < number_of_bricks and attempts < 10_000:
        attempts += 1
        old = random.choice(list(building))
        x, y, z = random.choice(list(cells(old)))
        sx, sy, sz = random.choice(STEPS)
        cell = (x + sx, y + sy, z + sz)        # en celle ved siden af den gamle mursten

        if cell in occupied:
            continue
        brick = brick_containing(cell, random.choice(my_direction))

        if inside_grid(brick, grid_size) and not (cells(brick) & occupied):
            building.add(brick)
            occupied |= cells(brick)

    return building
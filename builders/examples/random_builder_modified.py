import random

from config import BrickDirection, Building, MY_DIRECTIONS, DIMENSION


def random_builder_modified(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:

    building: Building = set()
    occupied_cells: set[tuple[int, int, int]] = set()

    directions_list = tuple(directions)

    # Estimate a suitable starting grid size.
    brick_volume = max(
        dx * dy * dz
        for dx, dy, dz in directions_list
    )

    required_volume = number_of_bricks * brick_volume

    estimated_grid_size = int(
        (required_volume / 0.5) ** (1 / dimension)
    ) + 1

    current_grid_size = max(
        grid_size,
        estimated_grid_size
    )

    failed_attempts = 0

    while len(building) < number_of_bricks:

        root = tuple(
            random.randrange(current_grid_size)
            for _ in range(dimension)
        )

        direction = random.choice(directions_list)
        dx, dy, dz = direction

        overlaps = False

        for x in range(root[0], root[0] + dx):
            for y in range(root[1], root[1] + dy):
                for z in range(root[2], root[2] + dz):
                    if (x, y, z) in occupied_cells:
                        overlaps = True
                        break
                if overlaps:
                    break
            if overlaps:
                break

        if overlaps:
            failed_attempts += 1

        else:
            brick = root + direction
            building.add(brick)

            for x in range(root[0], root[0] + dx):
                for y in range(root[1], root[1] + dy):
                    for z in range(root[2], root[2] + dz):
                        occupied_cells.add((x, y, z))

            failed_attempts = 0

        # Expand if either condition indicates that the grid is becoming difficult to use.
        grid_volume = current_grid_size ** dimension
        occupancy = len(occupied_cells) / grid_volume

        failure_threshold = max(100, len(building) * 10)

        if occupancy >= 0.60 or failed_attempts >= failure_threshold:
            current_grid_size = int(current_grid_size * 1.25) + 1
            failed_attempts = 0

    return building

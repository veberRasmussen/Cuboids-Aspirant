from config import DIMENSION, MY_DIRECTIONS, CANONICAL_BRICK, OVERLAPPING, Building, Brick
from common.bricks.touching_bricks import touching_bricks
from common.bricks.touch_type import touch_type
from LEGOcombinations.brick_connectivity import brick_connectivity
from LEGOcombinations.identical_buildings_detector import canonical_building_up_to_symmetry


def extensions(building: Building) -> list[Building]:
    """
    All legal ways to grow the building by one brick.

    A candidate is kept when it:
      - is not already part of the building,
      - does not overlap any brick in the building (no shared cells), and
      - is stud-attached (z differs by 1 and xy overlap) to at least one brick,
        so the building stays connected through studs, not side contact.
    """
    result: list[Building] = []
    for brick in building:
        for candidate in touching_bricks(brick, DIMENSION, MY_DIRECTIONS):
            if candidate in building:
                continue
            if any(touch_type(candidate, other) == OVERLAPPING for other in building):
                continue
            if not any(brick_connectivity(candidate, other) for other in building):
                continue
            result.append(building | {candidate})
    return result


def enumerate_buildings(number_of_bricks: int) -> set[tuple[Brick, ...]]:
    """
    All distinct connected buildings of the given size, up to symmetry.

    Buildings are grown one layer at a time from a single brick, and every
    building is stored in its canonical form so that duplicates reached via a
    different build order or a rotation collapse into one. Works for any n;
    larger n simply takes exponentially longer.
    """
    unique = {canonical_building_up_to_symmetry({CANONICAL_BRICK})}

    for _ in range(2, number_of_bricks + 1):
        next_layer: set[tuple[Brick, ...]] = set()
        for canonical in unique:
            building = set(canonical)
            for grown in extensions(building):
                next_layer.add(canonical_building_up_to_symmetry(grown))
        unique = next_layer

    return unique


def number_of_unique_n_buildings(number_of_bricks: int) -> int:
    return len(enumerate_buildings(number_of_bricks))


if __name__ == "__main__":
    print(number_of_unique_n_buildings(5))
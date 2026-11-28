from config import Building, Brick
from common.buildings.move_to_origin import move_building_to_origin


def canonical_building(building: Building) -> tuple[Brick, ...]:
    """
    Return a translation-invariant canonical form of a building.

    The building is shifted so its minimum coordinate on every axis is 0,
    then its bricks are sorted into a deterministic order. Two buildings
    with the same shape (up to translation) produce the same tuple, which
    is hashable and can be used as a key.
    """
    normalised = move_building_to_origin(building)
    return tuple(sorted(normalised))


def equal_buildings(first: Building, second: Building) -> bool:
    """
    Check whether two buildings are the same shape, up to translation.
    """
    return canonical_building(first) == canonical_building(second)


if __name__ == "__main__":
    a: Building = {(0, 0, 0, 4, 2, 1), (0, 2, 0, 4, 2, 1)}
    b: Building = {(5, 3, 0, 4, 2, 1), (5, 5, 0, 4, 2, 1)}  # samme form, forskudt

    print("canonical a", canonical_building(a))
    print("canonical b", canonical_building(b))
    print("equal", equal_buildings(a, b))
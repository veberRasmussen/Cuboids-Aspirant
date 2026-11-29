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


def rotate_building_quarter_turn(building: Building) -> Building:
    """
    Rotate the whole building 90 degrees about the vertical axis.

    This is a proper rotation (the studs keep pointing up): a brick's x and y
    extents swap, so the footprints (4, 2, 1) and (2, 4, 1) map onto each other.
    A cell [x, x + dx) x [y, y + dy) turns into [-y - dy, -y) x [x, x + dx).
    """
    return {
        (-y - dy, x, z, dy, dx, dz)
        for x, y, z, dx, dy, dz in building
    }


def canonical_building_up_to_symmetry(building: Building) -> tuple[Brick, ...]:
    """
    Canonical form that is invariant under the vertical-axis rotation group
    (0, 90, 180 and 270 degrees) as well as translation. Two buildings that are
    the same physical build, up to such a rotation, produce the same tuple.
    Mirror images stay distinct, since a brick can be rotated but not reflected.
    """
    forms = []
    rotated = building
    for _ in range(4):
        forms.append(canonical_building(rotated))
        rotated = rotate_building_quarter_turn(rotated)
    return min(forms)


if __name__ == "__main__":
    a: Building = {(0, 0, 0, 4, 2, 1), (0, 2, 0, 4, 2, 1)}
    b: Building = {(5, 3, 0, 4, 2, 1), (5, 5, 0, 4, 2, 1)}  # samme form, forskudt

    print("canonical a", canonical_building(a))
    print("canonical b", canonical_building(b))
    print("equal", equal_buildings(a, b))
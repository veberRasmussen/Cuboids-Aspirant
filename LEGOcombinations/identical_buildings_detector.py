from config import Building, Brick, DIMENSION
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


def reflect_building(building: Building, axes: tuple[int, ...]) -> Building:
    """
    Reflect every brick in the building across each axis in axes.

    Only the chosen axes are flipped; a brick occupying [root, root + extent)
    on an axis is mirrored to [-root - extent, -root), while its extent and
    the untouched axes stay the same.
    """
    return {
        tuple(
            -brick[axis] - brick[DIMENSION + axis] if axis in axes else brick[axis]
            for axis in range(DIMENSION)
        ) + brick[DIMENSION:]
        for brick in building
    }


def canonical_building_up_to_symmetry(building: Building) -> tuple[Brick, ...]:
    """
    Canonical form that is also invariant under a 180-degree rotation about the
    vertical axis (flipping x and y together). This is a proper rotation, so two
    buildings sharing this form are the same physical build; mirror images are
    kept distinct, since a brick cannot be reflected, only rotated.
    """
    rotation_axes = [(), (0, 1)]
    return min(
        canonical_building(reflect_building(building, axes))
        for axes in rotation_axes
    )


if __name__ == "__main__":
    a: Building = {(0, 0, 0, 4, 2, 1), (0, 2, 0, 4, 2, 1)}
    b: Building = {(5, 3, 0, 4, 2, 1), (5, 5, 0, 4, 2, 1)}  # samme form, forskudt

    print("canonical a", canonical_building(a))
    print("canonical b", canonical_building(b))
    print("equal", equal_buildings(a, b))
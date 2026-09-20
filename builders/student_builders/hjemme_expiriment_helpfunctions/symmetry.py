from config import Brick, Building, DIMENSION


def mirror_brick(
        brick: Brick,
        axis: int,
        dimension: int = DIMENSION
) -> Brick:
    """
    Mirror a brick around the origin along one axis.

    axis:
        0 = x-axis
        1 = y-axis
        2 = z-axis
    """

    root = list(brick[:dimension])
    direction = list(brick[dimension:])

    root[axis] = -root[axis] - direction[axis]

    return tuple(root + direction)


def mirror_building(
        building: Building,
        axis: int,
        dimension: int = DIMENSION
) -> Building:
    """Return a mirrored copy of a building."""

    return {
        mirror_brick(
            brick,
            axis,
            dimension
        )
        for brick in building
    }


def is_symmetric(
        building: Building,
        axis: int,
        dimension: int = DIMENSION
) -> bool:
    """Check whether a building is symmetric around an axis."""

    return mirror_building(
        building,
        axis,
        dimension
    ) == building
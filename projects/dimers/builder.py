from config import Building, BrickDirection


def create_building(number_of_bricks: int, dimension: int, directions: set[BrickDirection]) -> Building:
    """Genbrug jeres builder fra del I. En klods har 2*dimension heltal."""
    raise NotImplementedError("Tilpas jeres egen builder til n dimensioner.")

from config import BrickDirection, Building


def finite_inherited_colouring_builder(
    grid_size: int, directions: set[BrickDirection], dimension: int = 3,
) -> Building:
    """Alle placeringer med rod i gridet, også overlappende. Antallet bestemmes af gridet."""
    raise NotImplementedError("Generér den endelige del af den universelle gittergraf.")

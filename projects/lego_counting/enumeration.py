from projects.lego_counting.model import Building


def extensions(building: Building) -> set[Building]:
    """Alle lovlige udvidelser med én klods."""
    raise NotImplementedError("Generér lovlige udvidelser.")


def enumerate_buildings(number_of_bricks: int) -> set[Building]:
    """Alle bygninger, præcis én kanonisk repræsentant af hver."""
    raise NotImplementedError("Implementér den rekursive optælling.")

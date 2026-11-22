from projects.lego_counting.model import Brick, Building


def overlaps(first: Brick, second: Brick) -> bool:
    """Indre overlap."""
    raise NotImplementedError("Implementér overlaps.")


def attached(first: Brick, second: Brick) -> bool:
    """LEGO-fastgørelse, ikke almindelig fladekontakt."""
    raise NotImplementedError("Implementér attached.")


def valid_building(building: Building) -> bool:
    """Kontrollér form, heltalskoordinater, indre overlap og sammenhæng."""
    raise NotImplementedError("Implementér valid_building.")

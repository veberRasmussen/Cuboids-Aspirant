from pathlib import Path
from projects.lego_counting.model import Building


def draw_building(building: Building) -> None:
    """Vælg selv plotpakke; eventuelt tilpas repoets eksisterende 3D-visning."""
    raise NotImplementedError("Lav en visualisering.")


def export_ldraw(building: Building, path: Path) -> None:
    """Valgfrit alternativ til plot: eksport til .ldr med 3001.dat."""
    raise NotImplementedError("Implementér eventuelt LDraw-eksport.")

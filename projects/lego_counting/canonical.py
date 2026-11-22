from projects.lego_counting.model import Building


def canonical_key(building: Building) -> Building:
    """Ens nøgle under translation, vandret rotation og ombytning af klodsrækkefølge."""
    raise NotImplementedError("Implementér den kanoniske nøgle.")

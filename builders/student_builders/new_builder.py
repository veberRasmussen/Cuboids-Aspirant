
import random

from config import (
    MY_DIRECTIONS, BrickDirection, Building, DIMENSION, Brick,
    TOUCHING, OVERLAPPING,
)
from common.bricks.touch_type import touch_type

# ----------------------------------------------------------------------------
# INDSTILLINGER (leg med dem!)
# ----------------------------------------------------------------------------
LAYERS = 15      # antal z-lag. Ét lag giver max 4 farver, så brug mindst 2.
RESTARTS = 30   # hvor mange gange vi bygger forfra og beholder den "tætteste"


def _all_candidates(grid_size: int, directions: set[BrickDirection],
                    layers: int) -> dict[Brick, int]:
    """
    Lav ALLE sten, der kan stå i en lille boks (grid_size x grid_size x layers).

    Resultatet er en ordbog: sten -> antal sten den rører lige nu.
    Alle starter på 0, fordi bygningen er tom.

    En sten er en 6-tuple (x, y, z, dx, dy, dz): position + størrelse.
    Vi lader kun stenen stå, hvis den passer inde i boksen (x + dx <= grid_size).
    Det er det, der holder bygningen KOMPAKT.
    """
    candidates: dict[Brick, int] = {}
    for d in directions:
        for x in range(grid_size - d[0] + 1):
            for y in range(grid_size - d[1] + 1):
                for z in range(layers):
                    candidates[(x, y, z) + d] = 0
    return candidates


def _build_once(number_of_bricks: int, number_random_bricks: int,
                grid_size: int, directions: set[BrickDirection],
                layers: int) -> tuple[Building, int]:
    """
    Ét forsøg: byg en bygning sten for sten.
    Returnerer (bygning, samlet antal berøringer).
    """
    candidates = _all_candidates(grid_size, directions, layers)
    building: Building = set()
    total_touches = 0

    while len(building) < number_of_bricks and candidates:

        if not building:
            # FØRSTE STEN: den eneste, der må stå uden at røre noget,
            # for der er jo ikke andre sten at røre endnu.
            brick = random.choice(list(candidates))
            gained = 0
        else:
            # INGEN SVÆVENDE STEN: kun pladser der rører mindst én
            # eksisterende sten (tallet er >= 1) må vælges. Det betyder,
            # at hver ny sten hænger fast på bygningen, og hele bygningen
            # bliver derfor ét sammenhængende stykke.
            touching = {c: t for c, t in candidates.items() if t >= 1}
            if not touching:
                break   # ingen plads rører bygningen mere: stop her

            if len(building) < number_random_bricks:
                # STØJ: de første sten vælges tilfældigt, men KUN blandt
                # pladser der rører bygningen.
                brick = random.choice(list(touching))
                gained = touching[brick]
            else:
                # GRÅDIGT VALG: højeste berøringstal, uafgjort -> tilfældigt.
                best = max(touching.values())
                best_bricks = [c for c, t in touching.items() if t == best]
                brick = random.choice(best_bricks)
                gained = best

        building.add(brick)
        del candidates[brick]
        total_touches += gained

        # BILLIG OPERATION: vi gennemgår KUN forholdet mellem den nye sten
        # og kandidaterne. Vi genberegner aldrig hele grafen forfra.
        for c in list(candidates):
            t = touch_type(brick, c)
            if t == OVERLAPPING:
                del candidates[c]      # ville ligge ind i en eksisterende sten
            elif t == TOUCHING:
                candidates[c] += 1     # denne kandidat rører nu én sten mere

    return building, total_touches


def my_builder(
        number_of_bricks: int,
        number_random_bricks: int,
        grid_size: int = 10,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> Building:
    """
    "Kram-builderen": tilføj hele tiden den sten, der rører flest
    eksisterende sten. Gentag RESTARTS gange og behold den tætteste.

    number_random_bricks bruges som antal tilfældige startsten (støj).
    """
    assert dimension == 3, "denne builder antager 3 dimensioner"

    best_building: Building = set()
    best_touches = -1
    for _ in range(RESTARTS):
        building, touches = _build_once(
            number_of_bricks, number_random_bricks,
            grid_size, directions, LAYERS
        )
        if touches > best_touches:
            best_building, best_touches = building, touches
    return best_building


if __name__ == "__main__":
    # Selvtest: find bygningen med det højeste kromatiske tal over mange kørsler.
    from common.coloring_engine.satisfiability.colour_building import colour_building

    N_BRICKS = 40
    ATTEMPTS = 20
    best_chi = 0
    for attempt in range(ATTEMPTS):
        b = my_builder(N_BRICKS, 1, 10, MY_DIRECTIONS)
        chi, _ = colour_building(b)
        print(f"forsøg {attempt}: {len(b)} sten, kromatisk tal {chi}")
        best_chi = max(best_chi, chi)
    print("bedste kromatiske tal:", best_chi)

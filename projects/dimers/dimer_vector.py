
from itertools import product
from math import comb


DIMENSION = 7
CLIQUE_SIZE = 5


def generate_vectors(dimension):
    """Genererer alle vektorer med maksimalt ét nul."""

    return [
        v for v in product((-1, 0, 1), repeat=dimension)
        if v.count(0) <= 1
    ]


def separation(v1, v2):
    """Antal koordinater med modsatte fortegn."""

    return sum(a * b == -1 for a, b in zip(v1, v2))


def build_adjacency(vectors):
    """
    Opretter en bitmask for hver vektor.
    En bit er 1, hvis de to vektorer er separeret
    i præcis én koordinat.
    """

    n = len(vectors)
    adjacency = [0] * n
    comparisons = 0

    for i in range(n):
        for j in range(i + 1, n):
            comparisons += 1

            if separation(vectors[i], vectors[j]) == 1:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i

    return adjacency, comparisons


def find_cliques(adjacency, clique_size):
    """
    Finder alle cliques fra størrelse 1 til clique_size.

    Søger rekursivt:
    1. Par
    2. Tripler
    3. 4-cliques
    4. 5-cliques

    Kun vektorer, der passer med alle tidligere valgte
    vektorer, kan komme med i næste niveau.
    """

    n = len(adjacency)

    # Antal cliques for hver størrelse
    clique_counts = [0] * (clique_size + 1)
    clique_counts[1] = n

    recursive_calls = 0

    def search(depth, candidates):

        nonlocal recursive_calls
        recursive_calls += 1

        while candidates:

            # Tag den laveste kandidat
            bit = candidates & -candidates
            candidates ^= bit

            vertex = bit.bit_length() - 1

            new_depth = depth + 1

            # Vi har fundet en gyldig clique på dette niveau
            clique_counts[new_depth] += 1

            # Stop, hvis vi har nået den ønskede størrelse
            if new_depth == clique_size:
                continue

            # Behold kun vektorer, der også passer med
            # den netop valgte vektor.
            # candidates indeholder allerede kun større indeks.
            new_candidates = candidates & adjacency[vertex]

            # Fortsæt med næste niveau
            search(new_depth, new_candidates)

    # Start med alle vektorer som kandidater
    all_candidates = (1 << n) - 1

    search(0, all_candidates)

    return clique_counts, recursive_calls


def main():

    print("=" * 50)
    print("GENERERING AF VEKTORER")
    print("=" * 50)

    vectors = generate_vectors(DIMENSION)

    total_possible_vectors = 3 ** DIMENSION
    valid_vectors = len(vectors)
    removed_vectors = total_possible_vectors - valid_vectors

    print(f"Dimensioner:                 {DIMENSION}")
    print(f"Alle teoretiske vektorer:    {total_possible_vectors:,}")
    print(f"Gyldige vektorer:            {valid_vectors:,}")
    print(f"Frasorterede vektorer:       {removed_vectors:,}")

    print("\n" + "=" * 50)
    print("OPBYGNING AF FORBINDELSER")
    print("=" * 50)

    adjacency, comparisons = build_adjacency(vectors)

    edge_count = sum(mask.bit_count() for mask in adjacency) // 2

    print(f"Parvise sammenligninger:     {comparisons:,}")
    print(f"Gyldige par:                 {edge_count:,}")

    print("\n" + "=" * 50)
    print("CLIQUE-SØGNING")
    print("=" * 50)

    clique_counts, recursive_calls = find_cliques(
        adjacency,
        CLIQUE_SIZE
    )

    print(f"Rekursive søgekald:          {recursive_calls:,}")

    print("\n" + "=" * 50)
    print("RESULTATER")
    print("=" * 50)

    print(
        f"{'Størrelse':<15}"
        f"{'Mulige kombinationer':>22}"
        f"{'Gyldige cliques':>20}"
    )

    print("-" * 57)

    for size in range(1, CLIQUE_SIZE + 1):

        total = comb(valid_vectors, size)
        valid = clique_counts[size]
        rejected = total - valid

        print(
            f"{size:<15}"
            f"{total:>22,}"
            f"{valid:>20,}"
        )

        if size >= 2:
            percentage = (valid / total * 100) if total else 0

            print(f"  Frasorterede: {rejected:,}")
            print(f"  Gyldig andel: {percentage:.8f}%")

    print("\n" + "=" * 50)
    print("KONKLUSION")
    print("=" * 50)

    if clique_counts[CLIQUE_SIZE] == 0:
        print(
            f"Ingen gyldige {CLIQUE_SIZE}-cliques "
            f"findet i {DIMENSION} dimensioner."
        )
    else:
        print(
            f"Der blev fundet "
            f"{clique_counts[CLIQUE_SIZE]:,} gyldige "
            f"{CLIQUE_SIZE}-cliques."
        )


if __name__ == "__main__":
    main()

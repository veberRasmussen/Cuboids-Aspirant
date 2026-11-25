import networkx as nx
from common.coloring_engine.satisfiability.colour_graph import colour_graph
import random
import time
from config import MY_DIRECTIONS, COLORS, Colouring, Building, Brick, DIMENSION
import json
import os

SAVE_PATH = os.path.join(os.path.dirname(__file__), "best_building.json")

def save_building(building, filename=SAVE_PATH):
    with open(filename, "w") as f:
        json.dump([list(b) for b in building], f)

def load_building(filename=SAVE_PATH):
    with open(filename) as f:
        data = json.load(f)
    return {tuple(b) for b in data}


STEPS = [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1)]

# ---------- Grundfunktioner ----------

def cells(brick):
    x, y, z, dx, dy, dz = brick
    return {(x+i, y+j, z+k) for i in range(dx) for j in range(dy) for k in range(dz)}

def inside_grid(brick, grid_size):
    return all(0 <= x < grid_size and 0 <= y < grid_size and 0 <= z < grid_size
               for x, y, z in cells(brick))

def brick_containing(cell, direction):
    dx, dy, dz = direction
    i, j, k = random.randrange(dx), random.randrange(dy), random.randrange(dz)
    return (cell[0]-i, cell[1]-j, cell[2]-k) + tuple(direction)

def make_owner(building):
    owner = {}
    for b in building:
        for c in cells(b):
            owner[c] = b
    return owner

def add_brick(building, owner, brick):
    building.add(brick)
    for c in cells(brick):
        owner[c] = brick

def neighbours_of(brick, owner):
    found = set()
    for x, y, z in cells(brick):
        for sx, sy, sz in STEPS:
            other = owner.get((x+sx, y+sy, z+sz))
            if other is not None and other != brick:
                found.add(other)
    return found

def build_graph(building):
    owner = make_owner(building)
    return {b: neighbours_of(b, owner) for b in building}

def to_networkx(graph):
    """Laver jeres {mursten: {naboer}}-dict om til en networkx-graf."""
    g = nx.Graph()
    g.add_nodes_from(graph.keys())
    for brick, neighbours in graph.items():
        for n in neighbours:
            g.add_edge(brick, n)
    return g

def is_connected(building):
    if not building:
        return True
    graph = build_graph(building)
    start = next(iter(building))
    seen, stack = {start}, [start]
    while stack:
        b = stack.pop()
        for n in graph[b]:
            if n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) == len(building)


# ---------- Kliker (de "4-cliccere") ----------

def max_clique(graph):
    """Finder den største klike med Bron-Kerbosch. Hurtig nok, når hver mursten
    kun rører få andre, hvilket er tilfældet her."""
    best = []
    def bronk(R, P, X):
        nonlocal best
        if not P and not X:
            if len(R) > len(best):
                best = list(R)
            return
        pivot = next(iter(P | X))
        for v in list(P - graph.get(pivot, set())):
            bronk(R | {v}, P & graph[v], X & graph[v])
            P = P - {v}
            X = X | {v}
    bronk(set(), set(graph), set())
    return best

def clique_gain(brick, owner, graph):
    """Hvor stor en klike ville 'brick' blive en del af, hvis den blev tilføjet?"""
    neigh = neighbours_of(brick, owner)
    if not neigh:
        return 1
    sub = {b: (graph.get(b, set()) & neigh) for b in neigh}
    best_sub_clique = max_clique(sub)
    return len(best_sub_clique) + 1    # +1 for selve den nye mursten



# ---------- Tæt, klike-søgende placering ----------

def best_candidate(building, owner, graph, grid_size, dirs, tries=25, epsilon=0.10,
                    check_colour_every=5):
    """Som før, men tjekker indimellem om en kandidat faktisk hæver det kromatiske tal,
    og foretrækker sådanne kandidater stærkt."""
    legal = []
    best, best_score = None, (-1, -1, -1)
    bricks = list(building)

    current_k = None  # beregnes kun hvis nødvendigt (dyrt), så vi cacher det

    for attempt_i in range(tries):
        old = random.choice(bricks)
        x, y, z = random.choice(list(cells(old)))
        sx, sy, sz = random.choice(STEPS)
        cell = (x + sx, y + sy, z + sz)
        if cell in owner:
            continue
        brick = brick_containing(cell, random.choice(dirs))
        if not inside_grid(brick, grid_size):
            continue
        if any(c in owner for c in cells(brick)):
            continue

        touch = len(neighbours_of(brick, owner))
        gain = clique_gain(brick, owner, graph)

        colour_boost = 0
        if attempt_i % check_colour_every == 0:
            if current_k is None:
                current_k, _ = colour_graph(to_networkx(graph))
            trial_graph = dict(graph)
            trial_graph[brick] = neighbours_of(brick, owner)
            for n in trial_graph[brick]:
                trial_graph[n] = trial_graph[n] | {brick}
            trial_k, _ = colour_graph(to_networkx(trial_graph))
            if trial_k > current_k:
                colour_boost = 1

        score = (colour_boost, gain, touch)
        legal.append(brick)
        if score > best_score:
            best, best_score = brick, score

    if not legal:
        return None
    if random.random() < epsilon:
        return random.choice(legal)
    return best

def dense_building(number_of_bricks, grid_size=10, directions=MY_DIRECTIONS):
    dirs = list(directions)
    building, owner = set(), {}

    brick0 = None
    while brick0 is None:
        cell0 = tuple(random.randrange(grid_size) for _ in range(3))
        candidate = brick_containing(cell0, random.choice(dirs))
        if inside_grid(candidate, grid_size):
            brick0 = candidate
    add_brick(building, owner, brick0)

    failures = 0
    while len(building) < number_of_bricks and failures < 2000:
        graph = build_graph(building)
        brick = best_candidate(building, owner, graph, grid_size, dirs)
        if brick is None:
            failures += 1
        else:
            add_brick(building, owner, brick)
    return building

# ---------- Score og søgning ----------

def four_clique_bricks_v2(x, y, z):
    """Alternativ 4-klike: top-klodserne rækker ud over bundens kant,
    hvilket gør strukturen lettere at kæde sammen med naboklikker."""
    a = (x,   y,   z,   2, 4, 1)
    b = (x+2, y,   z,   2, 4, 1)
    c = (x+1, y-2, z+1, 2, 4, 1)
    d = (x+1, y+2, z+1, 2, 4, 1)
    return [a, b, c, d]

def chained_clique(anchor_brick, grid_size, max_tries=500):
    """Prøver at bygge en ny 4-klike (med four_clique_bricks_v2), hvor 'anchor_brick'
    indgår som én af de fire mursten, dvs. de to kliker deler netop den mursten."""
    ax, ay, az, adx, ady, adz = anchor_brick

    for _ in range(max_tries):
        # Prøv anchor_brick i hver af de fire roller (a, b, c, d) i en ny klike
        role = random.choice(['a', 'b', 'c', 'd'])

        if role == 'a':
            x, y, z = ax, ay, az
        elif role == 'b':
            x, y, z = ax - 2, ay, az
        elif role == 'c':
            x, y, z = ax - 1, ay + 2, az - 1
        else:  # 'd'
            x, y, z = ax - 1, ay - 2, az - 1

        bricks = four_clique_bricks_v2(x, y, z)
        if anchor_brick not in bricks:
            continue
        if not all(inside_grid(b, grid_size) for b in bricks):
            continue

        graph = build_graph(set(bricks))
        if len(max_clique(graph)) == 4:
            return set(bricks)

    return None

def place_four_clique(grid_size, max_tries=200):
    """Finder et tilfældigt sted i gitteret, hvor en 4-klike kan være, og
    bekræfter med max_clique, at det faktisk bliver en klike."""
    for _ in range(max_tries):
        x = random.randrange(grid_size - 3)
        y = random.randrange(grid_size - 3)
        z = random.randrange(grid_size - 1)
        bricks = four_clique_bricks(x, y, z)
        if all(inside_grid(b, grid_size) for b in bricks):
            graph = build_graph(set(bricks))
            if len(max_clique(graph)) == 4:
                return set(bricks)
    return None

def place_four_clique_near(existing_cells, grid_size, max_tries=300):
    """Som place_four_clique, men forsøger specifikt at placere den nye klike,
    så den rører eksisterende celler (eksempelvis en tidligere klike)."""
    if not existing_cells:
        return place_four_clique(grid_size, max_tries)

    existing_list = list(existing_cells)
    for _ in range(max_tries):
        # tag et tilfældigt punkt på/nær den eksisterende klike som anker
        ax, ay, az = random.choice(existing_list)
        sx, sy, sz = random.choice(STEPS)
        anchor = (ax + sx, ay + sy, az + sz)

        # prøv at placere en ny 4-klike, så dens "hjørne" ligger tæt på anker
        x = anchor[0] - random.randrange(0, 4)
        y = anchor[1] - random.randrange(0, 4)
        z = anchor[2] - random.randrange(0, 2)

        if x < 0 or y < 0 or z < 0:
            continue

        bricks = four_clique_bricks(x, y, z)
        if not all(inside_grid(b, grid_size) for b in bricks):
            continue

        new_cells = set().union(*(cells(b) for b in bricks))
        if new_cells & existing_cells:        # må ikke overlappe direkte
            continue

        # tjek at den rent faktisk rører den eksisterende klynge et sted
        touches_existing = any(
            (cx + sx, cy + sy, cz + sz) in existing_cells
            for cx, cy, cz in new_cells
            for sx, sy, sz in STEPS
        )
        if not touches_existing:
            continue

        graph = build_graph(set(bricks))
        if len(max_clique(graph)) == 4:
            return set(bricks)

    return None

def build_clique_skeleton(number_of_bricks, grid_size=12, directions=MY_DIRECTIONS,
                           num_cliques=3):
    dirs = list(directions)
    building, owner = set(), {}
    all_cells = set()

    for i in range(num_cliques):
        if i == 0:
            clique = place_four_clique(grid_size)
        else:
            clique = place_four_clique_near(all_cells, grid_size)

        if clique is None:
            continue

        overlap = any(c in owner for b in clique for c in cells(b))
        if overlap:
            continue

        for b in clique:
            add_brick(building, owner, b)
            all_cells |= cells(b)

    if not building:
        return dense_building(number_of_bricks, grid_size, directions)

    failures = 0
    while len(building) < number_of_bricks and failures < 3000:
        graph = build_graph(building)
        brick = best_candidate(building, owner, graph, grid_size, dirs)
        if brick is None:
            failures += 1
        else:
            add_brick(building, owner, brick)

    return building

def score(building):
    """(kromatisk tal, klikestørrelse, antal berøringer). Alle tre tæller i den rækkefølge."""
    graph = build_graph(building)
    nx_graph = to_networkx(graph)
    k, _ = colour_graph(nx_graph)
    clique = len(max_clique(graph))
    edges = sum(len(v) for v in graph.values()) // 2
    return (k, clique, edges)

def mutate(building, grid_size, dirs, changes=2):
    if len(building) <= changes:
        return None
    new = set(building) - set(random.sample(list(building), changes))
    if not is_connected(new):
        return None
    owner = make_owner(new)
    for _ in range(changes):
        graph = build_graph(new)
        brick = best_candidate(new, owner, graph, grid_size, dirs)
        if brick is None:
            return None
        add_brick(new, owner, brick)
    return new


def search(target=6, number_of_bricks=60, grid_size=10, steps=2000, accept_worse=0.07, max_seconds=60):
    dirs = list(MY_DIRECTIONS)
    start_time = time.time()
    current = dense_building(number_of_bricks, grid_size)
    current_score = score(current)
    best_ever, best_ever_score = current, current_score

    for step in range(steps):
        if time.time() - start_time > max_seconds:
            print("Tidsgrænse nået, stopper tidligt.")
            break

        candidate = mutate(current, grid_size, dirs)
        if candidate is None:
            continue
        s = score(candidate)

        if s >= current_score or random.random() < accept_worse:
            current, current_score = candidate, s

        if current_score > best_ever_score:
            best_ever, best_ever_score = current, current_score

        if step % 50 == 0:
            print(step, current_score, "| bedste:", best_ever_score)
        if best_ever_score[0] >= target:
            break

    return best_ever, best_ever_score


def search_with_restarts(target=6, attempts=10, number_of_bricks=60, grid_size=10,
                             steps=2000, accept_worse=0.07):
    """Kører search() flere gange fra bunden og beholder den bedste bygning på tværs
     af alle forsøg."""
    best_building, best_score = None, (-1, -1, -1)

    for attempt in range(attempts):
        print(f"--- Forsøg {attempt + 1}/{attempts} ---")
        building, s = search(target=target, number_of_bricks=number_of_bricks,
                                grid_size=grid_size, steps=steps, accept_worse=accept_worse)
        print(f"Forsøg {attempt + 1} gav:", s)

        if s > best_score:
            best_building, best_score = building, s

        if best_score[0] >= target:
            print("Målet er nået!")
            break

    return best_building, best_score

def search_grid(target=6, attempts_per_combo=3, steps=1000):
    """Afprøver forskellige (antal mursten, gitterstørrelse) og rapporterer bedste
    resultat for hver kombination."""
    combos = [
        (60, 10),
        (100, 10),
        (100, 12),
        (150, 12),
        (150, 15),
        (200, 15),
    ]
    results = []
    for bricks, grid in combos:
        print(f"\n=== {bricks} mursten, grid {grid} ===")
        building, s = search_with_restarts(
            target=target, attempts=attempts_per_combo,
            number_of_bricks=bricks, grid_size=grid, steps=steps
        )
        results.append((bricks, grid, s, building))
        print(f"Bedste for ({bricks}, {grid}):", s)
        if s[0] >= target:
            break

    results.sort(key=lambda r: r[2], reverse=True)
    return results

def skeleton_builder(number_of_bricks, number_random_bricks, grid_size, directions, dimension):
    """Bruges af tegneprogrammet: laver én bygning ad gangen."""
    building, _ = search(target=6, number_of_bricks=number_of_bricks,
                         grid_size=grid_size, steps=300, max_seconds=10)
    return building


def load_and_draw():
    """Henter den gemte bedste bygning fra filen."""
    return load_building()


if __name__ == "__main__":
    # Kører kun, når du starter DENNE fil direkte (ikke fra tegneprogrammet)
    best_building, best_score = search_with_restarts(
        target=6,
        attempts=200,
        number_of_bricks=100,
        grid_size=12,
        steps=3000,
        accept_worse=0.07
    )
    print("ENDELIGT RESULTAT:", best_score, "mursten:", len(best_building))
    save_building(best_building)
    print("Bygning gemt i", SAVE_PATH)


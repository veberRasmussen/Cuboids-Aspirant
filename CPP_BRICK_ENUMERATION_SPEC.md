# Spec: C++ port of distinct n-brick LEGO building enumeration

You are implementing a C++ program **from scratch**. There are no existing
helper files to reuse — everything needed is defined below. The reference
implementation is in Python and is correct but slow; your job is a fast,
standalone C++ equivalent that produces the **same counts**.

## 1. Goal

Count the number of **distinct connected buildings** made of `n` identical
LEGO bricks, where two buildings are considered the same if one can be turned
into the other by a translation and/or a rotation about the vertical axis.

The program must print, for `n = 1, 2, 3, ...`, the number of distinct
buildings of that size.

### Verified reference counts (use these as tests)

```
n = 1  ->          1
n = 2  ->         24
n = 3  ->       1560
n = 4  ->     119580
```

These are externally confirmed. If your program does not reproduce them
exactly, the implementation is wrong — do not "adjust" the counts.

## 2. Data model

- A **brick** is 6 integers: `(x, y, z, dx, dy, dz)`.
  - `(x, y, z)` is the position of the brick's minimum corner (may be negative).
  - `(dx, dy, dz)` is its size/extent. The brick occupies the integer cells in
    the half-open box `[x, x+dx) x [y, y+dy) x [z, z+dz)`.
- Suggested C++ type: `std::array<int, 6>` (call it `Brick`).
- A **building** is a set of bricks. Internally a canonical building is best
  represented as a **sorted `std::vector<Brick>`** (see canonical form below).

### Brick shape and allowed orientations

All bricks are 4 x 2 x 1. Because `dz` is always 1 and we only allow rotations
about the vertical axis, there are exactly **two allowed orientations**:

```
(dx, dy, dz) = (4, 2, 1)   // "long side along x"
(dx, dy, dz) = (2, 4, 1)   // "long side along y"
```

Call this set `ORIENTATIONS = { {4,2,1}, {2,4,1} }`.

The single starting brick (building of size 1) is:

```
START = (0, 0, 0, 4, 2, 1)
```

## 3. Geometry primitives

### Interval overlap (one axis)
Two half-open intervals `[a0, a1)` and `[b0, b1)` overlap iff
`a0 < b1 && b0 < a1`. They are **tangent** (touch, no overlap) iff
`a1 == b0 || b1 == a0`.

### 3D overlap (collision) — forbidden
Two bricks **overlap** (share at least one cell) iff their intervals overlap on
**all three** axes (x, y, and z). Two bricks in a valid building must never
overlap.

### Vertical stud attachment — the only legal connection
Two bricks are **connected** iff:
- their z-levels differ by exactly 1  (`|a.z - b.z| == 1`), **and**
- their x-intervals overlap **and** their y-intervals overlap.

This models studs: a brick connects only to a brick directly above or below it
with overlapping footprint. Bricks merely touching on the side (same z) are
**not** connected. Do NOT use generic "touching" as connection.

A building is **connected** if its bricks form one connected component under
this relation. (You get connectivity for free from the growth algorithm in
section 5 — every added brick attaches to an existing one — so you do not need
a separate connectivity check.)

## 4. Canonical form (this is the subtle part — read carefully)

Two buildings are "the same" up to **translation** and **rotation about the
vertical axis**. You reduce each building to one canonical representative so
duplicates collapse.

### 4a. Translate to origin
Given a building, compute the minimum x over all bricks, the minimum y, and the
minimum z. Subtract those minimums from every brick's `(x, y, z)` (leave
`(dx, dy, dz)` unchanged). Now the building's minimum corner is at `(0,0,0)`.

### 4b. Sort
Sort the bricks of the translated building in ascending lexicographic order
(compare `(x,y,z,dx,dy,dz)` element by element). The result is a
`std::vector<Brick>`; this is the **translation-canonical form**.
`std::array<int,6>` already has lexicographic `operator<`, and
`std::sort` on the vector gives a deterministic order.

### 4c. Rotation group (0, 90, 180, 270 degrees about the vertical axis)
A **90-degree rotation about the vertical z-axis** maps each brick:

```
(x, y, z, dx, dy, dz)  ->  (-y - dy, x, z, dy, dx, dz)
```

Note it swaps the x and y extents, so it maps `(4,2,1) <-> (2,4,1)`. This is a
**proper rotation** (studs keep pointing up).

The canonical form **up to symmetry** is:
1. For `k = 0, 1, 2, 3`: rotate the whole building `k` times by 90 degrees,
   then apply 4a + 4b to get a sorted vector.
2. Take the **minimum** of those 4 sorted vectors (lexicographic comparison of
   the vectors, element by element).

That minimum is the canonical key. Two buildings have the same key iff they are
equal up to translation + a vertical rotation.

### IMPORTANT — do not use reflections
Only the 4 proper rotations above are allowed. Do **not** add mirror/reflection
operations: a physical brick can be rotated but not mirrored, so mirror-image
(chiral) builds are genuinely distinct. Using reflections gives wrong (too
small) counts. Using only 180 degrees (skipping 90/270) gives wrong (too large)
counts — e.g. n=2 would give 37 instead of 24. You need exactly the 4 rotations.

## 5. Enumeration algorithm

Grow buildings one brick at a time, deduplicating each layer by canonical key.

### Extensions of a building (add one legal brick)
Given a building (as a set/vector of bricks), generate every legal
one-brick-larger building:

```
for each brick B in building:
    for each orientation (dx, dy, dz) in ORIENTATIONS:
        for each z in { B.z + B.dz,  B.z - dz }:      // directly above, directly below
            for each x such that [x, x+dx) overlaps [B.x, B.x+B.dx):
                for each y such that [y, y+dy) overlaps [B.y, B.y+B.dy):
                    candidate = (x, y, z, dx, dy, dz)
                    if candidate is already in the building: skip
                    if candidate overlaps (3D) ANY brick in the building: skip
                    emit (building + candidate)
```

The x-range where `[x, x+dx)` overlaps `[B.x, B.x+B.dx)` is
`x` from `B.x - dx + 1` to `B.x + B.dx - 1` inclusive. Same idea for y.
(Since `B.dz == 1`, "above" is `B.z + 1` and "below" is `B.z - 1`.)

This generates exactly the bricks that stud-attach to `B`; unioned over all
bricks `B`, that is every legal attachment to the building. The candidate is
automatically connected (it attaches to `B`); you only reject overlaps and
duplicates.

### Layered growth with dedup
```
layer = { canonical_key( { START } ) }          // n = 1, one building
for size = 2 .. N:
    next = empty set of canonical keys
    for each key in layer:
        building = the bricks stored in key          // the key IS a valid building
        for each grown in extensions(building):
            next.insert( canonical_key(grown) )
    layer = next
    print size, layer.size()
```

`count(n) = layer.size()` after the loop reaches `size = n`.
The canonical key is itself a `std::vector<Brick>`, i.e. a concrete building, so
you can iterate over its bricks directly to compute extensions.

## 6. C++ implementation notes (for speed — the whole point of the port)

- `using Brick = std::array<int,6>;` and
  `using Building = std::vector<Brick>;` (kept sorted = canonical form).
- Store the layer as `std::unordered_set<Building, Hash>` for O(1) dedup. You
  must provide a hash for `std::vector<std::array<int,6>>` (e.g. FNV-1a or a
  boost-style `hash_combine` over all 6*k ints). Alternatively use
  `std::set<Building>` (ordered, no hash needed, a bit slower).
- Generating `canonical_key`: build the 4 rotated+translated+sorted vectors and
  `std::min` them. Reserve/avoid reallocations in hot loops.
- Deduplicate candidates within one `extensions` call too if convenient, but the
  layer set dedups globally anyway.
- The counts explode (roughly ~75x per layer early on), so this is CPU-bound.
  Good hashing and avoiding per-candidate allocations matter most. Optional:
  parallelize the "for each key in layer" loop with a concurrent set or
  per-thread sets merged at the end.
- Use 32-bit `int` for coordinates; they stay small. Counts can exceed 2^31 for
  larger n, so store the **count** / sizes as `uint64_t`.

## 7. Program entry point

`main` should:
1. Read `N` from argv (default to 4 if absent).
2. Run the layered growth, printing `n <count>` for each `n` from 1 to N.
3. Ideally assert the first four counts equal `1, 24, 1560, 119580` so a wrong
   build is caught immediately.

## 8. Minimal correctness checklist

- [ ] Brick occupies `[x,x+dx) x [y,y+dy) x [z,z+dz)` (half-open).
- [ ] Overlap = overlap on all 3 axes; forbidden in a building.
- [ ] Connection = `|dz-diff| == 1` AND xy overlap (studs); nothing else.
- [ ] Two orientations only: `(4,2,1)` and `(2,4,1)`.
- [ ] Canonical key = min over the 4 vertical rotations of
      (translate-to-origin then sort). Rotation: `(x,y,z,dx,dy,dz) ->
      (-y-dy, x, z, dy, dx, dz)`.
- [ ] No reflections. All four rotations present (0/90/180/270).
- [ ] Output: 1, 24, 1560, 119580 for n = 1..4.

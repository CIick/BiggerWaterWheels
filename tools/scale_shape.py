"""Scale the game's 3 m water wheel shape up to a bigger wheel.

The wheel is scaled by diameter / 3 in its own plane (the shape's Y and Z, around the
wheel's centre) and not along the axle (the shape's X), so it stays as thick as the game's
small wheel and does not reach into the blocks beside it. The wood shaft (build stage
ORIGIN1WoodShaft) is not scaled at all, so it still meets the axles on either side.

A part's position and size are given in its parent's frame, which a rotated parent turns
away from the shape's axes, so each part is scaled in its own frame: by R^T S R, where S
is the scaling and R the part's rotation in the shape. A part turned only about the axle,
or by quarter turns, is scaled exactly; the few small parts tilted off the axle at other
angles get the nearest box. Texture coordinates are kept, so the textures stretch with the
parts. The build stage groups keep their names, so right-click construction works as in
the game.

    python -I scale_shape.py <waterwheel3m.json> <out.json> <diameter>
"""

import json
import math
import sys

ROOT = "MainOrigin"
UNSCALED = {"ORIGIN1WoodShaft"}
STAGES = [
    "ORIGIN1WoodShaft",
    "ORIGIN2Hubs",
    "ORIGIN3Spokes",
    "ORIGIN4Rims",
    "ORIGIN5Braces",
    "ORIGIN6NailsStrips",
    "ORIGIN7Paddles",
]
BASE_DIAMETER = 3


IDENTITY = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _transpose(a):
    return [[a[j][i] for j in range(3)] for i in range(3)]


def _apply(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _rotation(element):
    """The element's own rotation, as the game applies it: X, then Y, then Z on the matrix."""
    def axis(deg, i):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        j, k = [n for n in range(3) if n != i]
        m = [row[:] for row in IDENTITY]
        m[j][j], m[j][k], m[k][j], m[k][k] = c, -s, s, c
        return m
    r = IDENTITY
    for i, key in enumerate(("rotationX", "rotationY", "rotationZ")):
        if element.get(key):
            r = _mul(r, axis(element[key], i))
    return r


def _rounded(v):
    return [round(x, 4) + 0.0 for x in v]


def _scale_element(element, scale, parent_world):
    # `scale` is S in the shape's frame; this element's numbers are in its parent's frame.
    to_parent = _mul(_mul(_transpose(parent_world), scale), parent_world)
    world = _mul(parent_world, _rotation(element))
    local = _mul(_mul(_transpose(world), scale), world)
    origin = element.get("rotationOrigin", [0.0, 0.0, 0.0])
    new_origin = _apply(to_parent, origin)
    frm, to = element["from"], element["to"]
    offset = _apply(local, [f - o for f, o in zip(frm, origin)])
    new_from = [o + d for o, d in zip(new_origin, offset)]
    # Each edge of the box grows by how much S stretches that edge's direction in the shape.
    stretch = [math.sqrt(sum(local[r][i] ** 2 for r in range(3))) for i in range(3)]
    new_to = [f + (t - fr) * s for f, t, fr, s in zip(new_from, to, frm, stretch)]
    element["from"], element["to"] = _rounded(new_from), _rounded(new_to)
    if "rotationOrigin" in element:
        element["rotationOrigin"] = _rounded(new_origin)
    for child in element.get("children") or []:
        _scale_element(child, scale, world)


def scale_shape(shape, diameter):
    """Return a copy of the 3 m shape scaled to a wheel of `diameter` blocks."""
    if diameter <= BASE_DIAMETER or diameter % 2 == 0:
        raise ValueError(f"diameter must be an odd number above {BASE_DIAMETER}, got {diameter}")
    shape = json.loads(json.dumps(shape))
    roots = [e for e in shape["elements"] if e.get("name") == ROOT]
    if len(shape["elements"]) != 1 or len(roots) != 1:
        raise ValueError(f"expected a single top-level element named {ROOT}")
    names = [c.get("name") for c in roots[0].get("children") or []]
    if names != STAGES:
        raise ValueError(f"build stage groups changed in the game's shape: {names}")
    factor = diameter / BASE_DIAMETER
    scale = [[1.0, 0.0, 0.0], [0.0, factor, 0.0], [0.0, 0.0, factor]]
    if any(roots[0].get(k) for k in ("rotationX", "rotationY", "rotationZ")):
        raise ValueError(f"{ROOT} is rotated; the axle is expected along the shape's X")
    for stage in roots[0]["children"]:
        if stage["name"] not in UNSCALED:
            _scale_element(stage, scale, IDENTITY)
    # The shape now lives in this mod's domain; unqualified texture paths would be looked up there.
    shape["textures"] = {
        key: path if ":" in path else "game:" + path
        for key, path in (shape.get("textures") or {}).items()
    }
    return shape


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    source, out, diameter = argv[1], argv[2], int(argv[3])
    with open(source, encoding="utf-8-sig") as f:
        shape = json.load(f)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(scale_shape(shape, diameter), f, indent=1)
    print(f"Wrote {out} ({diameter} blocks, x{diameter / BASE_DIAMETER:.3f})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

import copy
import unittest

from scale_shape import STAGES, scale_shape


def _element(name, frm, to, children=None, origin=None):
    e = {"name": name, "from": list(frm), "to": list(to), "faces": {"north": {"texture": "#wood", "uv": [0, 0, 4, 4]}}}
    if origin is not None:
        e["rotationOrigin"] = list(origin)
    if children:
        e["children"] = children
    return e


def _shape():
    stages = [_element(name, [0, 0, 0], [1, 1, 1]) for name in STAGES]
    stages[0]["children"] = [_element("Shaft", [-8, -2, -1], [8, 2, 1])]
    paddle = _element("Paddle", [-4.5, 16.3, -0.5], [4.5, 22.3, 0.5], origin=[0, 0, 0],
                      children=[_element("Board", [1, 2, 3], [2, 4, 6], origin=[0.5, 1, 1.5])])
    stages[6]["children"] = [paddle]
    return {"textureWidth": 16, "elements": [_element("MainOrigin", [8, 8, 8], [8, 8, 8], children=stages)]}


def _find(element, name):
    if element["name"] == name:
        return element
    for child in element.get("children") or []:
        found = _find(child, name)
        if found:
            return found
    return None


class ScaleShapeTests(unittest.TestCase):
    def test_wheel_grows_in_its_plane_but_not_along_the_axle(self):
        scaled = scale_shape(_shape(), 5)
        root = scaled["elements"][0]
        self.assertEqual(root["from"], [8, 8, 8])
        paddle = _find(root, "Paddle")
        self.assertEqual(paddle["from"], [-4.5, 27.1667, -0.8333])
        self.assertEqual(paddle["to"], [4.5, 37.1667, 0.8333])
        board = _find(root, "Board")
        self.assertEqual(board["from"], [1.0, 3.3333, 5.0])
        self.assertEqual(board["to"], [2.0, 6.6667, 10.0])
        self.assertEqual(board["rotationOrigin"], [0.5, 1.6667, 2.5])

    def test_seven_scales_by_seven_thirds(self):
        paddle = _find(scale_shape(_shape(), 7)["elements"][0], "Paddle")
        self.assertEqual(paddle["to"][1], round(22.3 * 7 / 3, 4))
        self.assertEqual(paddle["to"][0], 4.5)

    def test_part_turned_about_the_axle_keeps_its_thickness(self):
        shape = _shape()
        spoke = _element("Spoke", [-1, 0, -1], [1, 12, 1], origin=[0, 0, 0])
        spoke["rotationX"] = 45
        shape["elements"][0]["children"][2]["children"] = [spoke]
        spoke = _find(scale_shape(shape, 5)["elements"][0], "Spoke")
        self.assertEqual(spoke["from"], [-1.0, 0.0, -1.6667])
        self.assertEqual(spoke["to"], [1.0, 20.0, 1.6667])

    def test_child_of_a_quarter_turned_part_is_scaled_in_its_parent_frame(self):
        # Turned a quarter about Z, the parent's own X runs along the shape's Y, which grows.
        shape = _shape()
        child = _element("Child", [2, 0, 0], [3, 1, 1])
        parent = _element("Parent", [0, 0, 0], [1, 1, 1], origin=[0, 0, 0], children=[child])
        parent["rotationZ"] = 90
        shape["elements"][0]["children"][2]["children"] = [parent]
        root = scale_shape(shape, 5)["elements"][0]
        self.assertEqual(_find(root, "Parent")["to"], [1.6667, 1.0, 1.6667])
        self.assertEqual(_find(root, "Child")["from"], [3.3333, 0.0, 0.0])
        self.assertEqual(_find(root, "Child")["to"], [5.0, 1.0, 1.6667])

    def test_wood_shaft_keeps_its_size(self):
        shaft = _find(scale_shape(_shape(), 7)["elements"][0], "Shaft")
        self.assertEqual(shaft["from"], [-8, -2, -1])
        self.assertEqual(shaft["to"], [8, 2, 1])

    def test_texture_coordinates_and_stage_names_are_kept(self):
        scaled = scale_shape(_shape(), 5)
        root = scaled["elements"][0]
        self.assertEqual([c["name"] for c in root["children"]], STAGES)
        self.assertEqual(_find(root, "Paddle")["faces"]["north"]["uv"], [0, 0, 4, 4])

    def test_textures_point_at_the_game_domain(self):
        shape = _shape()
        shape["textures"] = {"metal": "block/metal/sheet-plain/iron2", "wood": "game:block/wood/planks/generic"}
        self.assertEqual(scale_shape(shape, 5)["textures"], {
            "metal": "game:block/metal/sheet-plain/iron2",
            "wood": "game:block/wood/planks/generic",
        })

    def test_source_shape_is_not_changed(self):
        shape = _shape()
        before = copy.deepcopy(shape)
        scale_shape(shape, 5)
        self.assertEqual(shape, before)

    def test_rejects_sizes_that_are_not_odd_and_bigger(self):
        for diameter in (3, 4, 6, 1):
            with self.assertRaises(ValueError):
                scale_shape(_shape(), diameter)

    def test_rejects_a_shape_whose_stage_groups_changed(self):
        shape = _shape()
        shape["elements"][0]["children"].pop()
        with self.assertRaises(ValueError):
            scale_shape(shape, 5)


if __name__ == "__main__":
    unittest.main()

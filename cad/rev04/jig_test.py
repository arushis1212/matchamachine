"""Verify the jig B-reps, fastener stack, exported STEP and watertight printable meshes."""
from collections import Counter
from itertools import combinations
from math import isclose
import struct
import unittest
import cadquery as cq
import jig


def extent(shape):
    bb = shape.BoundingBox()
    return (bb.xlen, bb.ylen, bb.zlen)


class JigCheck(unittest.TestCase):
    def test_mounts(self):
        for body, x, diameter in ((jig.base(), -20, 3.4), (jig.pan(), 20, 3.4),
                                  (jig.beam(), -20, 3.0), (jig.beam(), 20, 3.2)):
            for y in (-3, 3):
                # Plug and no-go pins must distinguish each nominal hole.
                for margin, fits in ((-0.01, True), (0.01, False)):
                    gauge = jig.disc(x, y, -1, (diameter + margin) / 2, 32)
                    self.assertEqual(body.intersect(gauge).Volume() < 1e-7, fits)
        for expected, actual in zip((47, 12, 6), extent(jig.beam())):
            self.assertAlmostEqual(expected, actual)

    def test_fit_and_stack(self):
        for dummy in (False, True):
            parts = jig.assembly(dummy)
            self.assertEqual(len(parts), 12 if dummy else 10)
            for label, shape in parts.items():
                self.assertTrue(shape.isValid() and len(shape.Solids()) == 1, label)
            for (a, sa), (b, sb) in combinations(parts.items(), 2):
                self.assertLess(sa.intersect(sb).Volume(), 1e-7, (a, b))
            beam = parts["dummy" if dummy else "beam"]
            for a, b in [(parts["base"], beam), (beam, parts["pan"]), (parts["pan"], parts["cap"])]:
                self.assertAlmostEqual(a.distance(b), 0)
            for i in (0, 1):
                fixed = parts[f"screw_fixed_{i}"].BoundingBox()
                free = parts[f"screw_free_{i}"].BoundingBox()
                self.assertAlmostEqual(fixed.zmin, 0.6)
                self.assertAlmostEqual(fixed.zmax - 10, 9.6 if dummy else 3.6)
                self.assertAlmostEqual(parts["cap"].BoundingBox().zmax - free.zmax, 3.0)
                self.assertAlmostEqual(parts[f"nut_free_{i}"].BoundingBox().zmin - free.zmin, 0.8)
                self.assertAlmostEqual(parts[f"screw_free_{i}"].distance(parts["base"]), 1.2)
            self.assertAlmostEqual(parts["cap"].BoundingBox().zmax, 28.8)
            self.assertAlmostEqual(parts["nut_free_0"].distance(parts["nut_free_1"]), 0.5)

    def test_step_roundtrip(self):
        model = cq.importers.importStep(str(jig.HERE / "jig.step")).solids().vals()
        parts = jig.assembly()
        self.assertEqual(len(model), len(parts))
        self.assertTrue(all(item.isValid() for item in model))
        # Compare both location and volume. A stale export with shifted mounting features fails.
        def signature(s):
            return tuple(round(v, 4) for v in (*s.Center().toTuple(), *extent(s), s.Volume()))
        self.assertEqual(sorted(map(signature, model)), sorted(map(signature, parts.values())))

    def test_prints(self):
        seen = []
        for name, solid in jig.print_shapes():
            seen.append(name)
            self.assertAlmostEqual(solid.BoundingBox().zmin, 0)
            blob = (jig.HERE / f"jig_{name}.stl").read_bytes()
            count, = struct.unpack_from("<I", blob, 80)
            self.assertEqual(len(blob), 84 + count * 50)
            edges, volume = Counter(), 0
            for tri in struct.iter_unpack("<12fH", blob[84:]):
                a, b, c = tri[3:6], tri[6:9], tri[9:12]
                self.assertGreaterEqual(min(a[2], b[2], c[2]), -1e-5)
                self.assertEqual(len({a, b, c}), 3)
                edges.update(((a, b), (b, c), (c, a)))
                volume += cq.Vector(a).dot(cq.Vector(b).cross(cq.Vector(c))) / 6
            self.assertTrue(all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()), name)
            self.assertTrue(isclose(volume, solid.Volume(), rel_tol=0.002), (name, volume, solid.Volume()))
        self.assertEqual(set(seen), set(jig.PRINTS))

    def test_dead_load_screen(self):
        # Assumed solid plastic at 1.30 g/cm³, plus two M3×16 screws and two nuts.
        mass = (jig.pan().Volume() + jig.cap().Volume()) * 1.30 / 1000 + 2 * (1.16 + 0.38)
        print(f"Moving assembly estimate {mass:.2f} g, with a 20 g test piece {mass + 20:.2f} g")
        self.assertLess(mass + 20, 40)


if __name__ == "__main__":
    unittest.main(verbosity=2)

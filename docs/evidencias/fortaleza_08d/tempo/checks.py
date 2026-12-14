"""Run with python -m docs.evidencias.fortaleza_08d.tempo.checks."""
import struct
import unittest
from collections import Counter

from .audit import clocks, configuration, nal_types, sample_ranges


def table(*pairs):
    return struct.pack(">II", 0, len(pairs)) + b"".join(
        struct.pack(">Ii", count, value) for count, value in pairs)


class Timing(unittest.TestCase):
    def test_decode_and_display(self):
        stts = table((3, 10), (1, 11))
        ctts = table((1, 0), (1, 20), (2, -10))
        dts, pts, offsets = clocks(stts, ctts, 4, 41)
        self.assertEqual(dts, [0, 10, 20, 30])
        self.assertEqual(pts, [0, 30, 10, 20])
        self.assertEqual(offsets, [0, 20, -10, -10])
        self.assertEqual(clocks(stts, None, 4, 41)[1], dts)

    def test_inconsistent_tables(self):
        stts = table((3, 10))
        for base, composition, n, length in [
            (stts[:-1], None, 3, 30), (stts, None, 2, 30), (stts, None, 3, 31),
            (stts, table((2, 1)), 3, 30), (table((3, 0)), None, 3, 0),
            (stts, table((1, 0), (1, -10), (1, 0)), 3, 30),
        ]:
            with self.assertRaises(ValueError):
                clocks(base, composition, n, length)

    def test_packet_bounds(self):
        data = bytes.fromhex("000000030201ab")
        sei = bytes.fromhex("000000034e0180")
        self.assertEqual(nal_types(data), [1])
        self.assertEqual(nal_types(sei + data), [39, 1])
        self.assertEqual(nal_types(data + bytes.fromhex("00000003500180")), [1, 40])
        for invalid in [b"", data[:-1], sei, data + b"\0", bytes(7)]:
            with self.assertRaises(ValueError):
                nal_types(invalid)

    def test_sei_in_configuration(self):
        counts = Counter()
        h = bytes([1]) + bytes(20) + bytes.fromhex("03 01 a7 0001 0006 4e01 01010080")
        self.assertEqual(configuration(h, counts), (4, {39: 1}))
        self.assertEqual(counts, {1: 1})
        for bad in [h[:-1], h + b"x", h[:23] + b"\xa8" + h[24:]]:
            with self.assertRaises(ValueError):
                configuration(bad, Counter())

    def test_chunks(self):
        t = {b"stsz": struct.pack(">III", 0, 5, 3),
             b"stco": struct.pack(">IIII", 0, 2, 100, 116),
             b"stsc": struct.pack(">8I", 0, 2, 1, 2, 1, 2, 1, 1)}
        self.assertEqual(sample_ranges(t, (100, 121)), [(100, 105), (105, 110), (116, 121)])
        for bad in [109, 117]:
            with self.assertRaises(ValueError):
                sample_ranges({**t, b"stco": struct.pack(">4I", 0, 2, 100, bad)}, (100, 121))


if __name__ == "__main__":
    unittest.main()

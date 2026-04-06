import unittest
import math
from unittest.mock import MagicMock
import sys

# Mock numpy before importing the module that uses it
mock_np = MagicMock()
sys.modules["numpy"] = mock_np

from backend.navigation_demo import Position

class TestPosition(unittest.TestCase):
    def test_distance_to_standard(self):
        p1 = Position(0, 0)
        p2 = Position(3, 4)
        self.assertAlmostEqual(p1.distance_to(p2), 5.0)

    def test_distance_to_zero(self):
        p1 = Position(1.5, 2.5)
        p2 = Position(1.5, 2.5)
        self.assertEqual(p1.distance_to(p2), 0.0)

    def test_distance_to_negative(self):
        p1 = Position(-1, -1)
        p2 = Position(1, 1)
        self.assertAlmostEqual(p1.distance_to(p2), math.sqrt(8))

    def test_distance_to_horizontal(self):
        p1 = Position(10, 20)
        p2 = Position(15, 20)
        self.assertEqual(p1.distance_to(p2), 5.0)

    def test_distance_to_vertical(self):
        p1 = Position(10, 20)
        p2 = Position(10, 25)
        self.assertEqual(p1.distance_to(p2), 5.0)

    def test_distance_to_large(self):
        p1 = Position(1000, 1000)
        p2 = Position(1003, 1004)
        self.assertAlmostEqual(p1.distance_to(p2), 5.0)

    def test_distance_to_symmetry(self):
        p1 = Position(1.2, 3.4)
        p2 = Position(5.6, 7.8)
        self.assertEqual(p1.distance_to(p2), p2.distance_to(p1))

    def test_str_representation(self):
        p = Position(1.23, 4.56)
        self.assertEqual(str(p), "(1.2, 4.6)")

if __name__ == "__main__":
    unittest.main()

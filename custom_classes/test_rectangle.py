import unittest
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from custom_classes.rectangle import Rectangle


class TestRectangle(unittest.TestCase):

    def test_initialization(self):
        rect = Rectangle(length=10, width=5)
        self.assertEqual(rect.length, 10)
        self.assertEqual(rect.width, 5)

    def test_iteration(self):
        rect = Rectangle(length=42, width=17)
        items = list(rect)

        self.assertEqual(len(items), 2)
        self.assertEqual(items[0], {'length': 42})
        self.assertEqual(items[1], {'width': 17})

    def test_for_loop_iteration(self):
        rect = Rectangle(length=20, width=15)
        expected = [{'length': 20}, {'width': 15}]
        result = [item for item in rect]
        self.assertEqual(result, expected)

    def test_invalid_length_type(self):
        with self.assertRaises(TypeError):
            Rectangle(length="10", width=5)
        with self.assertRaises(TypeError):
            Rectangle(length=10.5, width=5)
        with self.assertRaises(TypeError):
            Rectangle(length=True, width=5)

    def test_invalid_width_type(self):
        with self.assertRaises(TypeError):
            Rectangle(length=10, width="5")
        with self.assertRaises(TypeError):
            Rectangle(length=10, width=5.5)
        with self.assertRaises(TypeError):
            Rectangle(length=10, width=False)

    def test_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            Rectangle(length=0, width=5)
        with self.assertRaises(ValueError):
            Rectangle(length=10, width=-3)

    def test_repr_and_equality(self):
        rect1 = Rectangle(length=10, width=5)
        rect2 = Rectangle(length=10, width=5)
        rect3 = Rectangle(length=8, width=5)
        self.assertEqual(repr(rect1), "Rectangle(length=10, width=5)")
        self.assertEqual(rect1, rect2)
        self.assertNotEqual(rect1, rect3)


if __name__ == '__main__':
    unittest.main()

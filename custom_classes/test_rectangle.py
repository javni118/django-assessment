import unittest
import sys
from pathlib import Path

# Ensure project root is in sys.path for direct execution
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from custom_classes.rectangle import Rectangle


class TestRectangle(unittest.TestCase):
    """Test suite verifying all requirements of the Rectangle class."""

    def test_initialization_with_valid_integers(self):
        """Verify Rectangle initializes properly with valid integers."""
        rect = Rectangle(length=10, width=5)
        self.assertEqual(rect.length, 10)
        self.assertEqual(rect.width, 5)

    def test_iteration_order_and_format(self):
        """
        Verify iteration yields:
        1. {'length': <VALUE_OF_LENGTH>}
        2. {'width': <VALUE_OF_WIDTH>}
        """
        rect = Rectangle(length=42, width=17)
        items = list(rect)

        # Must yield exactly two items
        self.assertEqual(len(items), 2)

        # 1st item must be length dictionary
        self.assertEqual(items[0], {'length': 42})

        # 2nd item must be width dictionary
        self.assertEqual(items[1], {'width': 17})

    def test_iteration_in_for_loop(self):
        """Verify iteration behaves correctly in a standard for loop."""
        rect = Rectangle(length=20, width=15)
        expected_output = [{'length': 20}, {'width': 15}]
        collected = []
        for val in rect:
            collected.append(val)
        self.assertEqual(collected, expected_output)

    def test_type_error_on_non_integer_length(self):
        """Verify TypeError is raised when length is not an int."""
        with self.assertRaises(TypeError):
            Rectangle(length="10", width=5)
        with self.assertRaises(TypeError):
            Rectangle(length=10.5, width=5)
        with self.assertRaises(TypeError):
            Rectangle(length=True, width=5)  # bool is subclass of int

    def test_type_error_on_non_integer_width(self):
        """Verify TypeError is raised when width is not an int."""
        with self.assertRaises(TypeError):
            Rectangle(length=10, width="5")
        with self.assertRaises(TypeError):
            Rectangle(length=10, width=5.5)
        with self.assertRaises(TypeError):
            Rectangle(length=10, width=False)

    def test_value_error_on_non_positive_dimensions(self):
        """Verify ValueError is raised for zero or negative dimensions."""
        with self.assertRaises(ValueError):
            Rectangle(length=0, width=5)
        with self.assertRaises(ValueError):
            Rectangle(length=10, width=-3)

    def test_repr_and_equality(self):
        """Verify string representation and equality comparisons."""
        rect1 = Rectangle(length=10, width=5)
        rect2 = Rectangle(length=10, width=5)
        rect3 = Rectangle(length=8, width=5)
        self.assertEqual(repr(rect1), "Rectangle(length=10, width=5)")
        self.assertEqual(rect1, rect2)
        self.assertNotEqual(rect1, rect3)


if __name__ == '__main__':
    unittest.main()

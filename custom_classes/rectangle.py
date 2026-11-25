class Rectangle:
    """
    A custom Rectangle class that requires integer length and width,
    and supports iteration yielding length and width in dictionary format.
    """

    def __init__(self, length: int, width: int):
        # Validate that length and width are strictly integers (not booleans)
        if not isinstance(length, int) or isinstance(length, bool):
            raise TypeError(f"length must be an integer, got {type(length).__name__}")
        if not isinstance(width, int) or isinstance(width, bool):
            raise TypeError(f"width must be an integer, got {type(width).__name__}")
        if length <= 0 or width <= 0:
            raise ValueError("length and width must be positive integers")

        self.length = length
        self.width = width

    def __iter__(self):
        """
        Iterates over the Rectangle instance.
        First yields {'length': <VALUE_OF_LENGTH>},
        followed by {'width': <VALUE_OF_WIDTH>}.
        """
        yield {'length': self.length}
        yield {'width': self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length}, width={self.width})"

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return False
        return self.length == other.length and self.width == other.width

class Rectangle:
    def __init__(self, length: int, width: int):
        if type(length) is not int or type(width) is not int:
            raise TypeError("Both length and width must be integers.")
        if length <= 0 or width <= 0:
            raise ValueError("Length and width must be positive integers.")

        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length}, width={self.width})"

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return False
        return self.length == other.length and self.width == other.width

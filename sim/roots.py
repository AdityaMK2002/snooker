"""Find when a distance polynomial first drops to zero.

Coefficients are listed from the constant term upwards.
"""
TOUCHING = 1e-10
HALVINGS = 60


def _value(coefficients, t):
    total = 0.0
    for c in reversed(coefficients):
        total = total * t + c
    return total


def _bisect(coefficients, low, high):
    low_positive = _value(coefficients, low) > 0
    for _ in range(HALVINGS):
        middle = (low + high) / 2
        if (_value(coefficients, middle) > 0) == low_positive:
            low = middle
        else:
            high = middle
    return low


def _turning_points(coefficients, end):
    slope = [i * c for i, c in enumerate(coefficients)][1:]
    if len(slope) < 2:
        return []
    points = [0.0, *_turning_points(slope, end), end]
    return [
        _bisect(slope, low, high)
        for low, high in zip(points, points[1:])
        if (_value(slope, low) > 0) != (_value(slope, high) > 0)
    ]


def first_fall(coefficients, end):
    """First time in [0, end] the value falls through zero, or None."""
    points = [0.0, *_turning_points(coefficients, end), end]
    for low, high in zip(points, points[1:]):
        start, stop = _value(coefficients, low), _value(coefficients, high)
        if start >= -TOUCHING and stop < -TOUCHING and stop < start:
            return low if start <= 0 else _bisect(coefficients, low, high)
    return None

"""
Mathematical helpers for attack patterns
Bezier curves, vector operations, parametric equations
"""
import math


def bezier_curve(control_points, t):
    """
    Calculate point on bezier curve using De Casteljau's algorithm
    Supports any-degree bezier curves

    Args:
        control_points: List of (x, y) tuples defining the curve
        t: Parameter from 0 to 1

    Returns:
        Tuple (x, y) of point on curve at parameter t
    """
    if not control_points:
        return (0, 0)

    if len(control_points) == 1:
        return control_points[0]

    # Clamp t to [0, 1]
    t = max(0.0, min(1.0, t))

    # De Casteljau's algorithm (recursive subdivision)
    n = len(control_points) - 1
    points = list(control_points)

    for r in range(1, n + 1):
        for i in range(n - r + 1):
            x = (1 - t) * points[i][0] + t * points[i + 1][0]
            y = (1 - t) * points[i][1] + t * points[i + 1][1]
            points[i] = (x, y)

    return points[0]


def bezier_tangent(control_points, t):
    """
    Calculate tangent (derivative) of bezier curve at parameter t
    Used to orient sprites along path

    Args:
        control_points: List of (x, y) tuples defining the curve
        t: Parameter from 0 to 1

    Returns:
        Angle in radians
    """
    if len(control_points) < 2:
        return 0

    # Calculate two nearby points to approximate tangent
    epsilon = 0.001
    t1 = max(0, t - epsilon)
    t2 = min(1, t + epsilon)

    p1 = bezier_curve(control_points, t1)
    p2 = bezier_curve(control_points, t2)

    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]

    return math.atan2(dy, dx)


def linear_interpolate(start, end, t):
    """
    Linear interpolation between two values

    Args:
        start: Starting value
        end: Ending value
        t: Parameter from 0 to 1

    Returns:
        Interpolated value
    """
    return start + (end - start) * t


def vector_length(x, y):
    """
    Calculate length of vector

    Args:
        x: X component
        y: Y component

    Returns:
        Length of vector
    """
    return math.sqrt(x * x + y * y)


def normalize_vector(x, y):
    """
    Normalize vector to unit length

    Args:
        x: X component
        y: Y component

    Returns:
        Tuple (x, y) of normalized vector
    """
    length = vector_length(x, y)
    if length == 0:
        return (0, 0)
    return (x / length, y / length)


def rotate_point(x, y, angle):
    """
    Rotate point around origin

    Args:
        x: X coordinate
        y: Y coordinate
        angle: Angle in radians

    Returns:
        Tuple (x, y) of rotated point
    """
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    new_x = x * cos_a - y * sin_a
    new_y = x * sin_a + y * cos_a

    return (new_x, new_y)


def circular_arc(center_x, center_y, radius, start_angle, end_angle, num_points):
    """
    Generate points along a circular arc

    Args:
        center_x: Center X coordinate
        center_y: Center Y coordinate
        radius: Circle radius
        start_angle: Starting angle in radians
        end_angle: Ending angle in radians
        num_points: Number of points to generate

    Returns:
        List of (x, y) tuples
    """
    points = []

    for i in range(num_points):
        t = i / (num_points - 1) if num_points > 1 else 0
        angle = start_angle + (end_angle - start_angle) * t

        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)

        points.append((x, y))

    return points


def figure_eight_curve(center_x, center_y, width, height, t):
    """
    Calculate point on figure-8 (lissajous) curve
    Uses parametric equation: x = sin(t), y = sin(2t)

    Args:
        center_x: Center X coordinate
        center_y: Center Y coordinate
        width: Width of figure-8
        height: Height of figure-8
        t: Parameter from 0 to 2*pi

    Returns:
        Tuple (x, y) of point on curve
    """
    # Lissajous curve with a=1, b=2
    x = center_x + width * math.sin(t)
    y = center_y + (height / 2) * math.sin(2 * t)

    return (x, y)


def sine_wave_offset(t, amplitude, frequency):
    """
    Calculate sine wave offset for lateral oscillation

    Args:
        t: Parameter
        amplitude: Wave amplitude
        frequency: Wave frequency

    Returns:
        Offset value
    """
    return amplitude * math.sin(t * frequency)


def clamp(value, min_value, max_value):
    """
    Clamp value to range

    Args:
        value: Value to clamp
        min_value: Minimum value
        max_value: Maximum value

    Returns:
        Clamped value
    """
    return max(min_value, min(max_value, value))


def distance(x1, y1, x2, y2):
    """
    Calculate distance between two points

    Args:
        x1, y1: First point
        x2, y2: Second point

    Returns:
        Distance
    """
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)

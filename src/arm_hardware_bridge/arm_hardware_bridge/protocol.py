"""Joint angles to servo degrees, and the text line sent to the board.

Line format:  S,<servo 1>,<servo 2>,...\\n   e.g.  S,90,120,45,90
"""
import math


def to_servo_degrees(radians, inverted=False):
    """Joint zero is the servo centre (90). The result is clamped to 0..180."""
    degrees = 90.0 + math.degrees(-radians if inverted else radians)
    return int(round(max(0.0, min(180.0, degrees))))


def encode(degrees):
    return ('S,' + ','.join(str(value) for value in degrees) + '\n').encode('ascii')

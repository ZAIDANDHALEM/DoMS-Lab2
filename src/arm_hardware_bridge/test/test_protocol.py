import math

from arm_hardware_bridge.protocol import encode, to_servo_degrees


def test_zero_is_the_servo_centre():
    assert to_servo_degrees(0.0) == 90


def test_limits_and_clamping():
    assert to_servo_degrees(math.pi / 2) == 180
    assert to_servo_degrees(-math.pi / 2) == 0
    assert to_servo_degrees(5.0) == 180
    assert to_servo_degrees(-5.0) == 0


def test_inverted_servo():
    assert to_servo_degrees(math.radians(30), inverted=True) == 60


def test_line_format():
    assert encode([90, 120, 45, 90]) == b'S,90,120,45,90\n'

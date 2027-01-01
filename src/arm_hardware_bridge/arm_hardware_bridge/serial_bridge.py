"""Forwards /arm_controller/joint_trajectory to servo motors over USB serial."""
import rclpy
import serial
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory

from arm_hardware_bridge.protocol import encode, to_servo_degrees

SEND_PERIOD = 0.02  # seconds, the same rate as the servo PWM signal


class SerialBridge(Node):
    def __init__(self):
        super().__init__('serial_bridge')
        self.declare_parameter('port', '')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('joints', ['joint1', 'joint2', 'joint3', 'joint4'])
        # Joints whose servo is mounted the other way round
        self.declare_parameter('inverted_joints', [''])

        self.joints = list(self.get_parameter('joints').value)
        self.inverted = set(self.get_parameter('inverted_joints').value)
        self.current = {name: 0.0 for name in self.joints}
        self.segments = []      # [(start time, end time, start, end), ...]
        self.last_line = None

        port = self.get_parameter('port').value
        self.serial = None
        if port:
            self.serial = serial.Serial(
                port, self.get_parameter('baudrate').value, timeout=0, write_timeout=1)
            self.get_logger().info(f'connected to {port}')
        else:
            self.get_logger().warn('no port given: servo commands are only printed')

        self.create_subscription(
            JointTrajectory, '/arm_controller/joint_trajectory', self.on_trajectory, 10)
        self.create_timer(SEND_PERIOD, self.send)

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def on_trajectory(self, msg):
        """Turn the trajectory into straight segments starting where the arm is now."""
        start_time = self.now()
        previous_time, previous = start_time, dict(self.current)
        segments = []
        for point in msg.points:
            if len(point.positions) != len(msg.joint_names):
                self.get_logger().error('ignored: positions do not match joint_names')
                return
            target = dict(previous)
            target.update({name: value for name, value in zip(msg.joint_names, point.positions)
                           if name in target})
            end_time = start_time + (
                point.time_from_start.sec + point.time_from_start.nanosec * 1e-9)
            segments.append((previous_time, end_time, previous, target))
            previous_time, previous = end_time, target
        self.segments = segments

    def update_current(self):
        now = self.now()
        while self.segments:
            start_time, end_time, start, end = self.segments[0]
            if now < end_time:
                ratio = (now - start_time) / (end_time - start_time)
                self.current = {n: start[n] + ratio * (end[n] - start[n]) for n in start}
                return
            self.current = dict(end)
            self.segments.pop(0)

    def send(self):
        if not self.segments:
            return
        self.update_current()
        line = encode([to_servo_degrees(self.current[name], name in self.inverted)
                       for name in self.joints])
        if line == self.last_line:
            return
        self.last_line = line
        if self.serial is None:
            if not self.segments:   # print where each motion ends, not every step
                self.get_logger().info(line.decode().strip())
            return
        try:
            self.serial.write(line)
        except serial.SerialException as error:
            self.get_logger().error(f'serial write failed: {error}', throttle_duration_sec=2.0)


def main():
    rclpy.init()
    try:
        rclpy.spin(SerialBridge())
    except serial.SerialException as error:
        print(f'Could not open the serial port: {error}')
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

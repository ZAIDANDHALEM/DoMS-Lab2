"""Publishes a repeating sequence of poses to /arm_controller/joint_trajectory."""
import rclpy
from builtin_interfaces.msg import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']
MOVE_TIME = 2.0  # seconds to reach each pose

# Joint angles in radians. All zeros is the arm pointing straight up.
POSES = [
    [0.0, 0.0, 0.0, 0.0],
    [0.8, 0.5, 0.7, 0.4],
    [-0.8, 0.5, 0.7, 0.4],
    [0.0, -0.4, 1.2, 0.8],
]


class TrajectoryPublisher(Node):
    def __init__(self):
        super().__init__('trajectory_publisher')
        self.publisher = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.index = 0
        self.create_timer(MOVE_TIME + 1.0, self.publish_next)

    def publish_next(self):
        point = JointTrajectoryPoint()
        point.positions = POSES[self.index]
        point.time_from_start = Duration(
            sec=int(MOVE_TIME), nanosec=int(MOVE_TIME % 1 * 1e9))
        self.publisher.publish(JointTrajectory(joint_names=JOINTS, points=[point]))
        self.get_logger().info(f'pose {self.index + 1}/{len(POSES)}: {POSES[self.index]}')
        self.index = (self.index + 1) % len(POSES)


def main():
    rclpy.init()
    try:
        rclpy.spin(TrajectoryPublisher())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

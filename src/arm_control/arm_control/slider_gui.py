"""Slider window that publishes to /arm_controller/joint_trajectory."""
import math
import tkinter as tk

import rclpy
from builtin_interfaces.msg import Duration
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']
MOVE_TIME = 0.3        # seconds given to the arm to reach the slider position
PUBLISH_PERIOD = 100   # milliseconds


class SliderGui:
    def __init__(self, node):
        self.publisher = node.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.last_sent = None

        self.window = tk.Tk()
        self.window.title('Arm control')
        self.sliders = []
        for row, name in enumerate(JOINTS):
            tk.Label(self.window, text=f'{name} (deg)').grid(row=row, column=0, padx=8)
            slider = tk.Scale(
                self.window, from_=-90, to=90, resolution=1, length=360, orient='horizontal')
            slider.grid(row=row, column=1, padx=8, pady=4)
            self.sliders.append(slider)
        tk.Button(self.window, text='Home', command=self.go_home).grid(
            row=len(JOINTS), column=1, pady=8)
        self.window.after(PUBLISH_PERIOD, self.publish_if_changed)

    def go_home(self):
        for slider in self.sliders:
            slider.set(0)

    def publish_if_changed(self):
        degrees = [slider.get() for slider in self.sliders]
        # Nothing is sent until a slider moves, so opening the window moves nothing.
        if self.last_sent is not None and degrees != self.last_sent:
            point = JointTrajectoryPoint()
            point.positions = [math.radians(value) for value in degrees]
            point.time_from_start = Duration(nanosec=int(MOVE_TIME * 1e9))
            self.publisher.publish(JointTrajectory(joint_names=JOINTS, points=[point]))
        self.last_sent = degrees
        if rclpy.ok():
            self.window.after(PUBLISH_PERIOD, self.publish_if_changed)
        else:
            self.window.destroy()


def main():
    rclpy.init()
    node = rclpy.create_node('slider_gui')
    try:
        SliderGui(node).window.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

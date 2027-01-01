# Lab 2: Robotic Arm, URDF, Simulation and Hardware Control

A 4-joint arm that moves in Gazebo, in RViz2 and on real servos from one command on `/arm_controller/joint_trajectory`.

## Team

| Name | ID |
|---|---|
| Zaid El-Sayed Abdel-Fadil | 2204036 |

## Repository

| Path | Contents |
|---|---|
| `src/arm_description` | URDF model (xacro) and RViz2 display |
| `src/arm_simulation` | Gazebo world, controllers and launch files |
| `src/arm_control` | `trajectory_publisher` and `slider_gui` |
| `src/arm_hardware_bridge` | `serial_bridge`, which sends the trajectories to the board |
| `firmware/arm_servos` | Arduino sketch |

## Build

Ubuntu 24.04 with ROS 2 Jazzy.

```bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-ros2controlcli ros-jazzy-xacro ros-jazzy-joint-state-publisher-gui \
  python3-serial python3-tk
git clone https://github.com/ZAIDANDHALEM/DoMS-Lab2.git lab2 && cd lab2
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash
```

## Run

Model only, with sliders in RViz2:

```bash
ros2 launch arm_description display.launch.py
```

Gazebo and RViz2, moved by the publisher node:

```bash
ros2 launch arm_simulation simulation.launch.py
ros2 run arm_control trajectory_publisher        # second terminal
```

Full pipeline, with the slider window and the real servos:

```bash
ros2 launch arm_simulation full_pipeline.launch.py port:=/dev/ttyUSB0
```

Without `port`, the bridge prints the servo commands instead of sending them.

One command from the terminal:

```bash
ros2 topic pub --once -w 1 /arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
  "{joint_names: [joint1, joint2, joint3, joint4],
    points: [{positions: [0.6, 0.5, 0.8, 0.5], time_from_start: {sec: 2}}]}"
```

![Gazebo and RViz2 after moving the sliders](docs/gazebo_and_rviz.png)

![Slider window](docs/slider_gui.png)

## How it works

- **Kinematic chain:** `base_link > joint1 > L1 > joint2 > L2 > joint3 > L3 > joint4 > end_effector`. `joint1` turns the arm about the vertical and the other three bend it. All zeros is the arm pointing straight up.
- **Links:** base 8 cm, L1 12 cm, L2 15 cm, L3 9 cm, end effector 6 cm. All have visual, collision and inertial parts.
- **Gazebo:** `gz_ros2_control` runs a `joint_trajectory_controller` named `arm_controller`, which listens on `/arm_controller/joint_trajectory`.
- **RViz2:** the real joint positions from Gazebo come back on `/joint_states`, and `robot_state_publisher` turns them into TF. RViz2 therefore shows the same motion.
- `ros_gz_bridge` carries the simulation clock to ROS 2.

## Hardware

ROS 2 PC → USB serial → Arduino → PWM → servos

- **Transport:** USB serial at 115200 baud, with `pyserial`.
- **Message format:** one text line, `S,<servo 1>,<servo 2>,...` and a newline. Example: `S,90,120,45,90`. The firmware ignores any line that is not complete and valid.
- **Angles:** whole degrees from 0 to 180. Joint zero is servo 90, and every value is clamped before it is sent.
- The bridge follows the trajectory timing and sends up to 50 positions per second, so the servos move smoothly.

| Arduino pin | Connects to |
|---|---|
| 3 | Servo 1 signal: `joint1`, base rotation |
| 5 | Servo 2 signal: `joint2` |
| 6 | Servo 3 signal: `joint3` (optional) |
| 9 | Servo 4 signal: `joint4` (optional) |
| GND | Servo supply GND (common ground) |

Power the servos from an external 5 V supply, not from the board's 5 V pin. Servos that are not connected can be left out; two are enough for the demo. If a servo turns the wrong way, add `-p inverted_joints:="['joint2']"` to the bridge command below.

Upload `firmware/arm_servos/arm_servos.ino` with the Arduino IDE. If the port cannot be opened, run `sudo usermod -aG dialout $USER` and log in again.

To run only the bridge:

```bash
ros2 run arm_hardware_bridge serial_bridge --ros-args -p port:=/dev/ttyUSB0
```

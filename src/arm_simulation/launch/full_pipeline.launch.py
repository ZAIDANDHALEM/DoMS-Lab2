"""Everything together: simulation, slider GUI and the bridge to the real servos.

Arguments:
  port:=/dev/ttyUSB0   serial port of the board; leave empty to run without it
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    simulation = os.path.join(
        get_package_share_directory('arm_simulation'), 'launch', 'simulation.launch.py')
    port = ParameterValue(LaunchConfiguration('port'), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value=''),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(simulation)),
        Node(package='arm_control', executable='slider_gui'),
        Node(package='arm_hardware_bridge', executable='serial_bridge', output='screen',
             parameters=[{'port': port}]),
    ])

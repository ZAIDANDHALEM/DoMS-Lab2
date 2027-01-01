"""Start Gazebo with the arm, its controllers and RViz2.

Arguments:
  gui:=false   run Gazebo without its window
  rviz:=false  do not open RViz2
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    description_share = get_package_share_directory('arm_description')
    share = get_package_share_directory('arm_simulation')
    world = os.path.join(share, 'worlds', 'arm_world.sdf')
    controllers = os.path.join(share, 'config', 'controllers.yaml')
    urdf = os.path.join(description_share, 'urdf', 'arm.urdf.xacro')
    description = ParameterValue(
        Command(['xacro ', urdf, ' use_gazebo:=true controllers_file:=', controllers]),
        value_type=str)

    # "-s" runs only the Gazebo server, without the window
    server_only = PythonExpression(
        ["'' if '", LaunchConfiguration('gui'), "' == 'true' else '-s '"])
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': ['-r ', server_only, world]}.items())

    spawn_arm = Node(
        package='ros_gz_sim', executable='create', output='screen',
        arguments=['-topic', 'robot_description', '-name', 'robotic_arm'])
    spawn_controllers = Node(
        package='controller_manager', executable='spawner', output='screen',
        arguments=['joint_state_broadcaster', 'arm_controller'])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        gazebo,
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock']),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': description, 'use_sim_time': True}]),
        spawn_arm,
        # The controllers exist only after the arm is in the world
        RegisterEventHandler(OnProcessExit(
            target_action=spawn_arm, on_exit=[spawn_controllers])),
        Node(package='rviz2', executable='rviz2',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(description_share, 'rviz', 'arm.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])

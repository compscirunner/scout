#!/usr/bin/env python3
"""Launch file for OAK-D IMU publisher"""

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='',  # No package, direct execution
            executable='/home/dave/robot/scripts/utilities/oak_imu_publisher.py',
            name='oak_imu_publisher',
            output='screen',
            parameters=[],
            remappings=[]
        )
    ])

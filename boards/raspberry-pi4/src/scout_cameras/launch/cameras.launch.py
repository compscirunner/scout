from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='scout_cameras',
            executable='camera_publisher',
            name='camera_publisher',
            output='screen',
        ),
        Node(
            package='scout_cameras',
            executable='victron_publisher',
            name='victron_publisher',
            output='screen',
        ),
        Node(
            package='scout_cameras',
            executable='resources_publisher',
            name='resources_publisher',
            output='screen',
        ),
    ])

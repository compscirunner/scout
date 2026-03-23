from launch import LaunchDescription
from launch_ros.actions import Node

cameras = ['hazcam0', 'hazcam1', 'hazcam2', 'vaddio']

def generate_launch_description():
    nodes = [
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
    ]

    for cam in cameras:
        nodes.append(Node(
            package='image_transport',
            executable='republish',
            name=f'republish_{cam}',
            remappings=[
                ('in', f'/scout/camera/{cam}'),
                ('out/compressed', f'/scout/camera/{cam}/compressed'),
            ],
            parameters=[{
                'in_transport': 'raw',
                'out_transport': 'compressed',
                'compressed.jpeg_quality': 50,
            }],
            output='screen',
        ))

    return LaunchDescription(nodes)

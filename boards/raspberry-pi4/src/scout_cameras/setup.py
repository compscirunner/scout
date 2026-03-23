from setuptools import setup
from glob import glob

package_name = 'scout_cameras'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    entry_points={
        'console_scripts': [
            'camera_publisher     = scout_cameras.camera_publisher:main',
            'victron_publisher    = scout_cameras.victron_publisher:main',
            'resources_publisher  = scout_cameras.resources_publisher:main',
        ],
    },
)

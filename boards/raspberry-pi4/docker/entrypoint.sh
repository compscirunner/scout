#!/bin/bash
set -e
source /opt/ros/jazzy/setup.bash
if [ -f /ros2_ws/install/setup.bash ]; then
    source /ros2_ws/install/setup.bash
    # ament_python packages don't add to AMENT_PREFIX_PATH automatically
    for pkg_dir in /ros2_ws/install/*/; do
        if [ -f "${pkg_dir}share/ament_index/resource_index/packages/$(basename $pkg_dir)" ]; then
            export AMENT_PREFIX_PATH="${pkg_dir%/}:$AMENT_PREFIX_PATH"
        fi
    done
fi
exec "$@"

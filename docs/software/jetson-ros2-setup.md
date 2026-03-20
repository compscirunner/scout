
# Jetson ROS 2 Container Setup Notes

## FFmpeg Image Transport Setup

1. The `ffmpeg_image_transport` package and `ffmpeg_image_transport_msgs` package need to be installed as separate repositories:
   - Main package: https://github.com/ros-misc-utilities/ffmpeg_image_transport.git (cuda_conversion branch)
   - Messages package: https://github.com/ros-misc-utilities/ffmpeg_image_transport_msgs.git

2. Both repositories must be cloned into the ROS workspace:
   ```bash
   git clone --branch cuda_conversion https://github.com/ros-misc-utilities/ffmpeg_image_transport.git src/ffmpeg_image_transport
   git clone https://github.com/ros-misc-utilities/ffmpeg_image_transport_msgs.git src/ffmpeg_image_transport_msgs
   ```

3. When building with colcon, both packages must be included:
   ```bash
   colcon build --symlink-install --packages-select ffmpeg_image_transport ffmpeg_image_transport_msgs
   ```

4. Dependencies required for ffmpeg_image_transport:
   - libavcodec-dev
   - libswresample-dev
   - libswscale-dev
   - libavutil-dev
   - libavformat-dev
   - libavdevice-dev
   - ffmpeg
   - libboost-dev
   - libboost-thread-dev
   - libboost-system-dev

5. The messages package contains the custom message definitions required by the main package.

## Dependency Management

1. For depthai-ros, we need to clone the repository and handle potential duplicate imports:
   ```bash
   git clone --branch humble https://github.com/luxonis/depthai-ros.git src/depthai-ros
   # Import additional dependencies if underlay.repos exists
   if [ -f src/depthai-ros/underlay.repos ]; then 
     vcs import src < src/depthai-ros/underlay.repos
   fi
   # Remove potentially duplicated depthai-ros directory that might be imported by vcs
   rm -rf src/luxonis/depthai-ros
   ```

2. Vision packages that need to be built from source on Jetson:
   - image_transport_plugins
   - vision_opencv (for cv_bridge)
   - image_pipeline
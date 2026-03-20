# Start from NVIDIA's ROS 2 Humble desktop for JetPack 6 (L4T r36.4.x)
FROM dustynv/ros:humble-desktop-l4t-r36.4.0

# Install system dependencies, ROS tools, and build essentials
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    python3-pip \
    python3-colcon-common-extensions \
    python3-rosdep \
    build-essential \
    cmake \
    python3-vcstool \
    wget \
    gnupg2 \
    lsb-release \
    usbutils \
    # udev # UDEV rules should be managed on the host
    libusb-1.0-0 \
    libusb-1.0-0-dev \
    python3-numpy \
    python3-matplotlib \
    python3-serial \
    nano \
    vim \
    curl \
    net-tools \
    iproute2 \
    ipython3 \
    && rm -rf /var/lib/apt/lists/*

# Install pyserial
RUN pip3 install pyserial

# Install depthai-core from source
RUN cd /tmp && \
    git clone --recursive https://github.com/luxonis/depthai-core.git --branch main && \
    cmake -S depthai-core -B depthai-core/build \
          -DBUILD_SHARED_LIBS=ON \
          -DCMAKE_INSTALL_PREFIX=/usr/local && \
    cmake --build depthai-core/build --target install -j$(nproc) && \
    ldconfig && \
    rm -rf /tmp/depthai-core

# UDEV rules for DepthAI/Movidius devices should be set up on the host system.
# The container will inherit device permissions when the device is passed through.
# RUN mkdir -p /etc/udev/rules.d/ && \
#     echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="03e7", MODE="0666"' > /etc/udev/rules.d/80-movidius.rules

# Initialize rosdep
RUN if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then rosdep init; fi && \
    rosdep update || \
    (echo "rosdep update failed on attempt 1, retrying in 60s..." >&2 && sleep 60 && rosdep update) || \
    (echo "rosdep update failed on attempt 2, retrying in 120s..." >&2 && sleep 120 && rosdep update) || \
    (echo "FATAL: rosdep update failed after 3 attempts." >&2 && exit 1)

# Install common ROS 2 packages
RUN rm -rf /var/lib/apt/lists/* && \
    (apt-get update || \
    (echo "apt-get update failed on attempt 1, retrying in 60s..." >&2 && sleep 60 && apt-get update) || \
    (echo "apt-get update failed on attempt 2, retrying in 120s..." >&2 && sleep 120 && apt-get update) || \
    (echo "FATAL: apt-get update failed after 3 attempts." >&2 && exit 1)) && \
    apt-get install -y --no-install-recommends \
    ros-humble-common-interfaces \
    ros-humble-image-transport \
    ros-humble-xacro \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher \
    && rm -rf /var/lib/apt/lists/*

# Create workspace and clone depthai-ros (humble branch)
WORKDIR /ros2_ws
RUN mkdir -p src
RUN git clone --branch humble https://github.com/luxonis/depthai-ros.git src/depthai-ros

# Import underlay dependencies if underlay.repos exists
RUN if [ -f src/depthai-ros/underlay.repos ]; then vcs import src < src/depthai-ros/underlay.repos; fi
# Remove the potentially duplicated depthai-ros directory that might have been imported by vcs,
# as indicated by rosdep errors (e.g., "luxonis/depthai-ros").
# This assumes the explicitly cloned src/depthai-ros is the intended primary version.
RUN rm -rf src/luxonis/depthai-ros

# Clone image_transport_plugins for OpenCV compatibility (must be built from source on Jetson)
RUN git clone -b humble https://github.com/ros-perception/image_transport_plugins.git src/image_transport_plugins

# Clone vision_opencv for cv_bridge (must be built from source on Jetson with L4T OpenCV)
RUN git clone --branch humble https://github.com/ros-perception/vision_opencv.git src/vision_opencv

# Clone image_pipeline to build its packages (camera_calibration, depth_image_proc, etc.) from source
RUN git clone --branch humble https://github.com/ros-perception/image_pipeline.git src/image_pipeline

# Clone diagnostics package (contains diagnostic_updater)
RUN git clone --branch ros2-humble https://github.com/ros/diagnostics.git src/diagnostics


# Clone ffmpeg_image_transport_msgs repository and copy local ffmpeg_image_transport
RUN git clone https://github.com/ros-misc-utilities/ffmpeg_image_transport_msgs.git src/ffmpeg_image_transport_msgs
COPY ROS2/src/ffmpeg_image_transport src/ffmpeg_image_transport
RUN ls -la src/ffmpeg_image_transport src/ffmpeg_image_transport_msgs

# Install additional multimedia dependencies for ffmpeg/image transport
RUN apt-get update && apt-get install -y --no-install-recommends \
    libogg-dev \
    libtheora-dev \
    libvorbis-dev \
    libavcodec-dev \
    libswresample-dev \
    libswscale-dev \
    libavutil-dev \
    libavformat-dev \
    libavdevice-dev \
    ffmpeg \
    libboost-dev \
    libboost-thread-dev \
    libboost-system-dev \
    && rm -rf /var/lib/apt/lists/*

# Install ROS 2 dependencies for the workspace
RUN rm -rf /var/lib/apt/lists/* && \
    (apt-get update || \
    (echo "apt-get update failed on attempt 1, retrying in 60s..." >&2 && sleep 60 && apt-get update) || \
    (echo "apt-get update failed on attempt 2, retrying in 120s..." >&2 && sleep 120 && apt-get update) || \
    (echo "FATAL: apt-get update failed after 3 attempts." >&2 && exit 1)) && \
   . /opt/ros/humble/install/setup.bash && \
    rosdep install --from-paths src --ignore-src -r -y \
    --skip-keys="depthai libopencv-dev python3-opencv cv_bridge ffmpeg_image_transport_msgs image_transport_plugins diagnostic_updater foxglove_msgs rviz_imu_plugin ros-humble-ffmpeg-image-transport-msgs ros-humble-image-transport-plugins ros-humble-diagnostic-updater ros-humble-foxglove_msgs ros-humble-rviz-imu-plugin libopencv-imgproc-dev ffmpeg" \
    && rm -rf /var/lib/apt/lists/*

# Build in stages - first build cv_bridge
RUN . /opt/ros/humble/install/setup.bash && \
    colcon build --symlink-install \
    --packages-up-to cv_bridge \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

# Build ffmpeg_image_transport and its message package
RUN . /opt/ros/humble/install/setup.bash && \
    . install/setup.sh && \
    echo "DEBUG: Checking nvcc & PATH before ffmpeg_image_transport build" && \
    echo "PATH is: $PATH" && \
    which nvcc || echo "nvcc not in PATH" && \
    ls -l /usr/local/cuda/bin/nvcc || echo "nvcc not found at /usr/local/cuda/bin/nvcc" && \
    ls -l /usr/bin/nvcc || echo "nvcc not at /usr/bin/nvcc (this is the problematic path from error)" && \
    export CUDACXX="/usr/local/cuda/bin/nvcc" && \
    echo "DEBUG: CUDACXX is set to $CUDACXX" && \
    colcon build --symlink-install \
    --packages-select ffmpeg_image_transport ffmpeg_image_transport_msgs \
    --cmake-args -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_COMPILER="/usr/local/cuda/bin/nvcc" \
    --event-handlers console_direct+

# Build critical packages first in small groups
RUN . /opt/ros/humble/install/setup.bash && \
    . install/setup.sh && \
    colcon build --symlink-install \
    --packages-select image_transport compressed_image_transport compressed_depth_image_transport theora_image_transport \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

# Build the remaining packages in the workspace
RUN . /opt/ros/humble/install/setup.bash && \
    . install/setup.sh && \
    MAKEFLAGS="-j1" colcon build --symlink-install \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

# Entrypoint script to source ROS and workspace overlays
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]

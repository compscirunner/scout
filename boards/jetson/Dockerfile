# Start from NVIDIA's ROS 2 Jazzy desktop for JetPack 6 (L4T r36.4.x / Ubuntu 24.04)
FROM dustynv/ros:jazzy-desktop-r36.4.0-cu128-24.04

# Update ROS GPG key (fixes expired key issue)
RUN curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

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
RUN pip3 install pyserial --break-system-packages

# Install depthai-core from source
RUN cd /tmp && \
    git clone --recursive https://github.com/luxonis/depthai-core.git --branch v2.30.0 && \
    cmake -S depthai-core -B depthai-core/build \
          -DBUILD_SHARED_LIBS=ON \
          -DCMAKE_INSTALL_PREFIX=/usr/local && \
    cmake --build depthai-core/build --target install -j2 && \
    ldconfig && \
    rm -rf /tmp/depthai-core

# Initialize rosdep
RUN if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then rosdep init; fi && \
    rosdep update || \
    (echo "rosdep update failed on attempt 1, retrying in 60s..." >&2 && sleep 60 && rosdep update) || \
    (echo "rosdep update failed on attempt 2, retrying in 120s..." >&2 && sleep 120 && rosdep update) || \
    (echo "FATAL: rosdep update failed after 3 attempts." >&2 && exit 1)

# Install common ROS 2 packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-common-interfaces \
    ros-jazzy-image-transport \
    ros-jazzy-xacro \
    ros-jazzy-robot-state-publisher \
    ros-jazzy-joint-state-publisher \
    ros-jazzy-foxglove-bridge \
    && rm -rf /var/lib/apt/lists/*

# Create workspace and clone depthai-ros (jazzy branch)
WORKDIR /ros2_ws
RUN mkdir -p src
RUN git clone --branch jazzy https://github.com/luxonis/depthai-ros.git src/depthai-ros

# Import underlay dependencies if underlay.repos exists
RUN if [ -f src/depthai-ros/underlay.repos ]; then vcs import src < src/depthai-ros/underlay.repos; fi
RUN rm -rf src/luxonis/depthai-ros

# Clone image_transport_plugins for OpenCV compatibility
RUN git clone -b jazzy https://github.com/ros-perception/image_transport_plugins.git src/image_transport_plugins

# Clone vision_opencv for cv_bridge (built from source for L4T OpenCV)
RUN git clone --branch rolling https://github.com/ros-perception/vision_opencv.git src/vision_opencv

# Clone image_pipeline from source
RUN git clone --branch jazzy https://github.com/ros-perception/image_pipeline.git src/image_pipeline

# Clone diagnostics package
RUN git clone --branch ros2-jazzy https://github.com/ros/diagnostics.git src/diagnostics

# Clone ffmpeg_image_transport and msgs
RUN git clone https://github.com/ros-misc-utilities/ffmpeg_image_transport_msgs.git src/ffmpeg_image_transport_msgs
COPY ros2/src/ffmpeg_image_transport src/ffmpeg_image_transport
RUN ls -la src/ffmpeg_image_transport src/ffmpeg_image_transport_msgs

# Install additional multimedia dependencies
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
RUN apt-get update && \
    . /opt/ros/jazzy/setup.bash && \
    rosdep install --from-paths src --ignore-src -r -y \
    --skip-keys="depthai libopencv-dev python3-opencv cv_bridge ffmpeg_image_transport_msgs image_transport_plugins diagnostic_updater foxglove_msgs rviz_imu_plugin ros-jazzy-ffmpeg-image-transport-msgs ros-jazzy-image-transport-plugins ros-jazzy-diagnostic-updater ros-jazzy-foxglove_msgs ros-jazzy-rviz-imu-plugin libopencv-imgproc-dev ffmpeg" \
    && rm -rf /var/lib/apt/lists/*

# Build cv_bridge first
RUN . /opt/ros/jazzy/setup.bash && \
    colcon build --symlink-install \
    --packages-up-to cv_bridge \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

# Build ffmpeg_image_transport
RUN . /opt/ros/jazzy/setup.bash && \
    . install/setup.sh && \
    export CUDACXX="/usr/local/cuda/bin/nvcc" && \
    colcon build --symlink-install \
    --packages-select ffmpeg_image_transport ffmpeg_image_transport_msgs \
    --cmake-args -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_COMPILER="/usr/local/cuda/bin/nvcc" \
    --event-handlers console_direct+

# Build image transport plugins
RUN . /opt/ros/jazzy/setup.bash && \
    . install/setup.sh && \
    colcon build --symlink-install \
    --packages-select image_transport compressed_image_transport compressed_depth_image_transport theora_image_transport \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

# Build remaining packages
RUN . /opt/ros/jazzy/setup.bash && \
    . install/setup.sh && \
    MAKEFLAGS="-j1" colcon build --symlink-install \
    --parallel-workers 1 \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --event-handlers console_direct+

COPY entrypoint.jazzy.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]

# Install foxglove_msgs for H.264 CompressedVideo bridge
RUN apt-get update && apt-get install -y --no-install-recommends     ros-jazzy-foxglove-msgs     && rm -rf /var/lib/apt/lists/*

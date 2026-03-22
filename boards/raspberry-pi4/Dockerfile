# Pi 4 ROS 2 Jazzy — camera streaming node
# arm64 / Ubuntu 24.04 Noble
FROM ros:jazzy-ros-base

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip \
    python3-colcon-common-extensions \
    python3-rosdep \
    build-essential \
    cmake \
    git \
    curl \
    nano \
    net-tools \
    iproute2 \
    v4l-utils \
    gstreamer1.0-tools \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-libav \
    libgstreamer1.0-dev \
    libgstreamer-plugins-base1.0-dev \
    python3-gi \
    gir1.2-gstreamer-1.0 \
    ros-jazzy-image-transport \
    ros-jazzy-image-transport-plugins \
    ros-jazzy-compressed-image-transport \
    ros-jazzy-camera-info-manager \
    ros-jazzy-v4l2-camera \
    ros-jazzy-foxglove-bridge \
    ros-jazzy-sensor-msgs \
    ros-jazzy-std-msgs \
    python3-opencv \
    bluez \
    ros-jazzy-cv-bridge \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libswscale-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install victron-ble --break-system-packages

RUN if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then rosdep init; fi && \
    rosdep update

# Build ffmpeg_image_transport from source (needs msgs + encoder_decoder + transport)
WORKDIR /ros2_ws
RUN git clone https://github.com/ros-misc-utilities/ffmpeg_image_transport_msgs.git src/ffmpeg_image_transport_msgs && \
    git clone https://github.com/ros-misc-utilities/ffmpeg_encoder_decoder.git src/ffmpeg_encoder_decoder && \
    git clone https://github.com/ros-misc-utilities/ffmpeg_image_transport.git src/ffmpeg_image_transport && \
    . /opt/ros/jazzy/setup.sh && \
    apt-get update && rosdep install --from-paths src --ignore-src -y && \
    colcon build --packages-select ffmpeg_image_transport_msgs ffmpeg_encoder_decoder ffmpeg_image_transport && \
    rm -rf build log

COPY src /ros2_ws/src
RUN . /opt/ros/jazzy/setup.sh && . /ros2_ws/install/setup.sh && \
    colcon build --packages-select scout_cameras && \
    rm -rf build log

COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["ros2", "launch", "scout_cameras", "cameras.launch.py"]

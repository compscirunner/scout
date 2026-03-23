#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
import cv2
import threading
import time


class CameraPublisher(Node):
    def __init__(self):
        super().__init__('camera_publisher')

        # PS3 Eye (OV534): 15fps is the lowest supported rate at 640x480.
        # 3 cameras at 30fps = ~55 MB/s isochronous USB bandwidth -> packet loss -> tearing.
        # 3 cameras at 15fps = ~27 MB/s -> clean frames.
        # vaddio is a different chipset, 10fps is fine.
        # Stable symlinks created by /etc/udev/rules.d/99-scout-cameras.rules
        # PS3 Eyes identified by USB port, Vaddio by VID:PID — survives USB re-enumeration
        self.cameras = [
            ('/dev/hazcam0', 'hazcam0', 640, 480, 15),
            ('/dev/hazcam1', 'hazcam1', 640, 480, 15),
            ('/dev/hazcam2', 'hazcam2', 640, 480, 15),
            ('/dev/vaddio',  'vaddio',  640, 360, 10),
        ]

        self.publishers_ = {}
        self.caps = {}

        for dev, name, w, h, fps in self.cameras:
            topic = f'/scout/camera/{name}/compressed'
            self.publishers_[name] = self.create_publisher(CompressedImage, topic, 1)
            cap = cv2.VideoCapture(dev, cv2.CAP_V4L2)
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'YUYV'))
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
            cap.set(cv2.CAP_PROP_FPS, fps)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            if cap.isOpened():
                self.caps[name] = (cap, w, h, fps)
                self.get_logger().info(f'Opened {dev} -> {topic} @ {w}x{h} {fps}fps')
            else:
                self.get_logger().warn(f'Failed to open {dev}')

        for name, (cap, w, h, fps) in self.caps.items():
            t = threading.Thread(target=self.capture_loop,
                                 args=(name, cap, fps), daemon=True)
            t.start()

    def capture_loop(self, name, cap, fps):
        pub = self.publishers_[name]
        interval = 1.0 / fps
        next_publish = time.monotonic()
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, 50]

        while rclpy.ok():
            now = time.monotonic()
            if now < next_publish:
                time.sleep(0.001)
                continue
            ret, frame = cap.read()
            if not ret:
                continue
            next_publish = now + interval
            ok, buf = cv2.imencode('.jpg', frame, encode_params)
            if not ok:
                continue
            msg = CompressedImage()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = name
            msg.format = 'jpeg'
            msg.data = buf.tobytes()
            pub.publish(msg)


def main():
    rclpy.init()
    node = CameraPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

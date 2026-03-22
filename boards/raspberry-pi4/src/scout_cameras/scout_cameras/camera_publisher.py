#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import threading
import time


class CameraPublisher(Node):
    def __init__(self):
        super().__init__('camera_publisher')
        self.bridge = CvBridge()

        # Camera configs: (device, topic_name, width, height, fps)
        self.cameras = [
            ('/dev/video0', 'hazcam0', 640, 480, 10),
            ('/dev/video1', 'hazcam1', 640, 480, 10),
            ('/dev/video4', 'hazcam2', 640, 480, 10),
            ('/dev/video2', 'vaddio',  640, 360, 10),
        ]

        self.publishers_ = {}
        self.caps = {}

        for dev, name, w, h, fps in self.cameras:
            topic = f'/scout/camera/{name}'
            self.publishers_[name] = self.create_publisher(Image, topic, 1)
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
                                 args=(name, cap, w, h, fps), daemon=True)
            t.start()

    def capture_loop(self, name, cap, w, h, fps):
        pub = self.publishers_[name]
        interval = 1.0 / fps
        next_publish = time.monotonic()
        while rclpy.ok():
            now = time.monotonic()
            if now < next_publish:
                cap.grab()  # drain buffer without decoding
                continue
            ret, frame = cap.read()
            if not ret:
                continue
            next_publish = now + interval
            msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = name
            pub.publish(msg)


def main():
    rclpy.init()
    node = CameraPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

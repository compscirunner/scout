#!/usr/bin/env python3
"""Bridge: ffmpeg_image_transport_msgs/FFMPEGPacket → foxglove_msgs/CompressedVideo

The OAK-D MyriadX hardware encoder outputs H.264 Annex B (baseline, no B-frames)
which is exactly what Foxglove's Image panel expects for foxglove.CompressedVideo.
"""
import rclpy
from rclpy.node import Node
from ffmpeg_image_transport_msgs.msg import FFMPEGPacket
from foxglove_msgs.msg import CompressedVideo


TOPIC_PAIRS = [
    ('/scout/jetson/oak/rgb/image_raw/ffmpeg',
     '/scout/jetson/oak/rgb/image_raw/h264'),
]


class H264Bridge(Node):
    def __init__(self):
        super().__init__('h264_bridge')
        for in_topic, out_topic in TOPIC_PAIRS:
            pub = self.create_publisher(CompressedVideo, out_topic, 1)
            self.create_subscription(
                FFMPEGPacket, in_topic,
                lambda msg, p=pub: self._relay(msg, p), 1)
            self.get_logger().info(f'Bridging {in_topic} → {out_topic}')

    def _relay(self, msg: FFMPEGPacket, pub):
        out = CompressedVideo()
        out.timestamp = msg.header.stamp
        out.frame_id = msg.header.frame_id
        out.format = 'h264'
        out.data = bytes(msg.data)
        pub.publish(out)


def main():
    rclpy.init()
    rclpy.spin(H264Bridge())


if __name__ == '__main__':
    main()

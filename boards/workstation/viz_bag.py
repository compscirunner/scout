#!/usr/bin/env python3
"""
Visualize a WANDER ROSbag in Rerun.

Usage:
    python3 viz_bag.py <path/to/bag.mcap>             # saves to bag.rrd
    python3 viz_bag.py <path/to/bag_dir/>             # finds the .mcap inside
    python3 viz_bag.py <path/to/bag.mcap> 5000        # limit to first 5000 messages

Then open the .rrd file:
    rerun scout_2026-03-22_17-37-57.rrd
"""

import sys
import pathlib
import struct
import collections

import numpy as np
import rerun as rr
from mcap.stream_reader import StreamReader
from mcap.records import Schema, Channel, Message

# ── Topic → Rerun entity path mapping ─────────────────────────────────────────
CAMERA_TOPICS = {
    "/scout/camera/hazcam0/compressed":            "cameras/hazcam0",
    "/scout/camera/hazcam1/compressed":            "cameras/hazcam1",
    "/scout/camera/vaddio/compressed":             "cameras/vaddio",
    "/scout/jetson/oak/rgb/image_raw/compressed":  "cameras/oak_rgb",
    "/scout/jetson/oak/stereo/image_raw/compressed": "cameras/oak_stereo",
}
IMU_TOPIC = "/scout/jetson/oak/imu/data"


def find_mcap(path: str) -> pathlib.Path:
    p = pathlib.Path(path)
    if p.is_file() and p.suffix == ".mcap":
        return p
    if p.is_dir():
        mcaps = list(p.glob("*.mcap"))
        if not mcaps:
            raise FileNotFoundError(f"No .mcap found in {p}")
        return mcaps[0]
    raise FileNotFoundError(f"Not a file or directory: {path}")


def decode_compressed_image(data: bytes):
    """Deserialize sensor_msgs/CompressedImage CDR payload → (format, bytes)."""
    # CDR header: 4 bytes
    offset = 4
    # Header (stamp + frame_id string)
    sec, nanosec = struct.unpack_from("<II", data, offset)
    offset += 8
    frame_len = struct.unpack_from("<I", data, offset)[0]
    offset += 4 + frame_len
    if frame_len % 4:
        offset += 4 - (frame_len % 4)
    # format string
    fmt_len = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    fmt = data[offset:offset + fmt_len - 1].decode("utf-8")
    offset += fmt_len
    if fmt_len % 4:
        offset += 4 - (fmt_len % 4)
    # data array
    data_len = struct.unpack_from("<I", data, offset)[0]
    offset += 4
    img_bytes = data[offset:offset + data_len]
    return fmt, img_bytes


def decode_imu(data: bytes):
    """Deserialize sensor_msgs/Imu CDR payload → dict of floats."""
    offset = 4  # CDR header
    # Header
    sec, nanosec = struct.unpack_from("<II", data, offset)
    offset += 8
    frame_len = struct.unpack_from("<I", data, offset)[0]
    offset += 4 + frame_len
    if frame_len % 4:
        offset += 4 - (frame_len % 4)
    # orientation quaternion (x,y,z,w) + 9-element covariance
    ox, oy, oz, ow = struct.unpack_from("<dddd", data, offset)
    offset += 32 + 72  # skip covariance
    # angular velocity
    avx, avy, avz = struct.unpack_from("<ddd", data, offset)
    offset += 24 + 72
    # linear acceleration
    lax, lay, laz = struct.unpack_from("<ddd", data, offset)
    return {
        "orientation": (ox, oy, oz, ow),
        "angular_velocity": (avx, avy, avz),
        "linear_acceleration": (lax, lay, laz),
    }


def visualize(mcap_path: pathlib.Path, max_messages: int = 0):
    out_path = mcap_path.parent.parent.name + "_" + mcap_path.stem + ".rrd"
    # Use just the bag dir name as output filename if stem is the same
    bag_name = mcap_path.parent.name
    out_path = bag_name + ".rrd"

    rr.init("wander/scout")
    rr.save(out_path)
    print(f"Writing to {out_path}")

    schemas_by_id: dict[int, str] = {}
    channels_by_id: dict[int, Channel] = {}
    topic_counts: collections.Counter = collections.Counter()
    msg_count = 0

    print(f"Reading {mcap_path} ...")

    with open(mcap_path, "rb") as f:
        reader = StreamReader(f, record_size_limit=None)
        try:
            for record in reader.records:
                if isinstance(record, Schema):
                    schemas_by_id[record.id] = record.name

                elif isinstance(record, Channel):
                    channels_by_id[record.id] = record

                elif isinstance(record, Message):
                    ch = channels_by_id.get(record.channel_id)
                    if ch is None:
                        continue
                    topic = ch.topic
                    ts_ns = record.log_time
                    rr.set_time("log_time", timestamp=ts_ns / 1e9)

                    try:
                        if topic in CAMERA_TOPICS:
                            entity = CAMERA_TOPICS[topic]
                            fmt, img_bytes = decode_compressed_image(record.data)
                            media_type = "image/jpeg" if fmt == "jpeg" else "image/png"
                            rr.log(entity, rr.EncodedImage(contents=img_bytes, media_type=media_type))
                            topic_counts[topic] += 1

                        elif topic == IMU_TOPIC:
                            imu = decode_imu(record.data)
                            ax, ay, az = imu["linear_acceleration"]
                            wx, wy, wz = imu["angular_velocity"]
                            rr.log("imu/accel", rr.Scalar(np.sqrt(ax**2 + ay**2 + az**2)))
                            rr.log("imu/gyro/x", rr.Scalar(wx))
                            rr.log("imu/gyro/y", rr.Scalar(wy))
                            rr.log("imu/gyro/z", rr.Scalar(wz))
                            topic_counts[topic] += 1

                    except Exception as e:
                        pass  # skip malformed individual messages

                    msg_count += 1
                    if msg_count % 500 == 0:
                        print(f"  {msg_count} messages processed ...")
                    if max_messages and msg_count >= max_messages:
                        break

        except Exception as e:
            print(f"Stream ended at {msg_count} messages: {e}")

    print(f"\nDone. Logged {msg_count} messages:")
    for t, c in sorted(topic_counts.items()):
        print(f"  {c:6d}  {t}")
    print(f"\nOpen with:  rerun {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    path = find_mcap(sys.argv[1])
    max_msgs = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    visualize(path, max_messages=max_msgs)

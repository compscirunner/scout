#!/bin/bash
# Transfer completed ROSbags from Jetson to Proxmox cold storage.
# Bags land in /mnt/wander-archive/rosbags/incoming/ and get pulled
# from there by workstation or Mac mini for processing.
set -e

BAG_DIR=${1:-~/rosbags}
ARCHIVE=root@192.168.0.224
DEST=/mnt/wander-archive/rosbags/incoming

echo "==> Transferring bags from $BAG_DIR to $ARCHIVE:$DEST ..."
rsync -av --progress \
    --include="*/" \
    --include="*.db3" \
    --include="*.mcap" \
    --include="metadata.yaml" \
    --exclude="*" \
    "$BAG_DIR/" "$ARCHIVE:$DEST/"

# Bags are root-owned (written by docker), so use sudo to clean up
echo "==> Cleaning up local bags (sudo required for root-owned files)..."
sudo find "$BAG_DIR" -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} +
sudo find "$BAG_DIR" -maxdepth 1 -name "*.log" -delete

echo "==> Done."
ssh $ARCHIVE "ls -lh $DEST/"

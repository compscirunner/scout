#!/bin/bash
# Transfer completed ROSbags from Jetson to Proxmox cold storage.
# Bags land in /mnt/wander-archive/rosbags/incoming/ and get pulled
# from there by workstation or Mac mini for processing.
set -e

BAG_DIR=${1:-~/rosbags}
ARCHIVE=root@192.168.0.224
DEST=/mnt/wander-archive/rosbags/incoming

echo "==> Transferring bags from $BAG_DIR to $ARCHIVE:$DEST ..."
rsync -av --progress --remove-source-files \
    --include="*/" \
    --include="*.db3" \
    --include="*.mcap" \
    --include="metadata.yaml" \
    --exclude="*" \
    "$BAG_DIR/" "$ARCHIVE:$DEST/"

echo "==> Done."
ssh $ARCHIVE "ls -lh $DEST/"

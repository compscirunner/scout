#!/bin/bash
# Transfer completed ROSbags from Jetson to Mac mini for processing.
# Run after a session, or wire into the dock/shutdown sequence.
set -e

BAG_DIR=${1:-~/rosbags}
MINI=dave@192.168.0.66
DEST=/Volumes/rosbags/incoming

echo "==> Transferring bags from $BAG_DIR to $MINI:$DEST ..."
rsync -av --progress --remove-source-files \
    --include="*/" \
    --include="*.db3" \
    --include="*.mcap" \
    --include="metadata.yaml" \
    --exclude="*" \
    "$BAG_DIR/" "$MINI:$DEST/"

echo "==> Done."
ssh $MINI "ls -lh $DEST/"

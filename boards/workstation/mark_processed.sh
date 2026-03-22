#!/bin/bash
# Move a bag from incoming to processed on the Proxmox archive.
# Run after workstation has finished processing a bag.
set -e

BAG_NAME=${1:?Usage: mark_processed.sh <bag_name>}
ARCHIVE=root@192.168.0.224
ARCHIVE_INCOMING=/mnt/wander-archive/rosbags/incoming
ARCHIVE_PROCESSED=/mnt/wander-archive/rosbags/processed

echo "==> Marking $BAG_NAME as processed..."
ssh $ARCHIVE "mv $ARCHIVE_INCOMING/$BAG_NAME $ARCHIVE_PROCESSED/$BAG_NAME && echo moved"

echo "==> Archive state:"
ssh $ARCHIVE "echo 'incoming:' && ls $ARCHIVE_INCOMING/ && echo 'processed:' && ls $ARCHIVE_PROCESSED/"

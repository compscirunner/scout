#!/bin/bash
# Pull ROSbags from Proxmox cold storage to local workstation for processing.
# After processing, move bags to processed/ on the archive.
set -e

ARCHIVE=root@192.168.0.224
ARCHIVE_INCOMING=/mnt/wander-archive/rosbags/incoming
ARCHIVE_PROCESSED=/mnt/wander-archive/rosbags/processed
LOCAL_DIR=${1:-~/rosbags/incoming}

mkdir -p "$LOCAL_DIR"

# Check what's available
AVAILABLE=$(ssh $ARCHIVE "ls $ARCHIVE_INCOMING/ 2>/dev/null | wc -l")
if [ "$AVAILABLE" -eq 0 ]; then
    echo "==> No bags in archive incoming. Nothing to pull."
    exit 0
fi

echo "==> $AVAILABLE bag(s) available in archive:"
ssh $ARCHIVE "ls -lh $ARCHIVE_INCOMING/"

echo ""
echo "==> Pulling to $LOCAL_DIR ..."
rsync -av --progress \
    "$ARCHIVE:$ARCHIVE_INCOMING/" \
    "$LOCAL_DIR/"

echo "==> Done. Bags ready for processing in $LOCAL_DIR"
echo ""
echo "After processing, mark complete with:"
echo "  ./mark_processed.sh <bag_name>"

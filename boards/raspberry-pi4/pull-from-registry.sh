#!/bin/bash
set -e

REGISTRY=192.168.0.156:5001
IMAGE=rover-ros2-jazzy
FULL_TAG=$REGISTRY/$IMAGE:latest

echo "==> Pulling $FULL_TAG from registry..."
docker pull $FULL_TAG

echo "==> Tagging as $IMAGE:latest..."
docker tag $FULL_TAG $IMAGE:latest

echo "==> Restarting scout-cameras container..."
cd $HOME/ros2-pi
docker compose up -d --force-recreate scout-cameras

echo "==> Done!"
docker ps --filter name=scout-cameras

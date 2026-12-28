#!/bin/bash
TAG=$1
source /opt/ros/humble/setup.bash; source ~/ov_ws/install/setup.bash
cd ~/part5
pkill -f run_subscribe_msckf; pkill -f "ros2 bag"; sleep 2
ros2 launch ov_msckf subscribe.launch.py config_path:=$HOME/part5/config/estimator_config.yaml max_cameras:=1 use_stereo:=false > ${TAG}_log.txt 2>&1 &
LPID=$!; sleep 5
ros2 bag record /ov_msckf/poseimu -o $TAG > /dev/null 2>&1 &
RPID=$!; sleep 3
ros2 bag play walk_bag
sleep 5
kill -INT $RPID; sleep 3
kill -INT $LPID; sleep 3
pkill -f run_subscribe_msckf
grep "dist =" ${TAG}_log.txt | tail -1 | grep -o "dist = .*"
echo "finished $TAG"

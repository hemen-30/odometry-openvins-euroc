#!/bin/bash
# usage: ~/run_one.sh SEQUENCE_FOLDER TAG   e.g. ~/run_one.sh V1_02_medium v102_a
SEQ=$1; TAG=$2
source /opt/ros/humble/setup.bash; source ~/ov_ws/install/setup.bash
pkill -f run_subscribe_msckf; pkill -f "ros2 bag"; sleep 2
echo "processes before start:"; pgrep -af run_subscribe_msckf || echo "  none (good)"
ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav max_cameras:=1 use_stereo:=false > ~/runs/${TAG}_log.txt 2>&1 &
LPID=$!; sleep 5
ros2 bag record /ov_msckf/poseimu -o ~/runs/${TAG} > /dev/null 2>&1 &
RPID=$!; sleep 3
echo "OpenVINS instances running:"; pgrep -af run_subscribe_msckf | wc -l
ros2 bag play ~/datasets/${SEQ} --topics /cam0/image_raw /imu0
sleep 5
kill -INT $RPID; sleep 3
kill -INT $LPID; sleep 3
pkill -f run_subscribe_msckf
echo "finished $TAG"

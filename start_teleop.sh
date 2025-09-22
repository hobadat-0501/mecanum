#!/bin/bash

# Script to launch Keyboard Teleop for Mecanum Robot
# Author: dat  
# Date: 2025-09-22

echo "=== Starting Mecanum Robot Keyboard Control ==="
echo ""
echo "Make sure the simulation is running first!"
echo ""
echo "Keyboard Controls:"
echo "  u   i   o"
echo "  j   k   l"
echo "  m   ,   ."
echo ""
echo "- i/k: forward/backward"
echo "- j/l: left/right strafe"  
echo "- u/o: forward+turn left/right"
echo "- m/.: backward+turn left/right"
echo "- q/z: increase/decrease speed"
echo "- CTRL+C: quit"
echo ""

# Source ROS 2 and the workspace
source /opt/ros/humble/setup.bash
cd /home/dat/workspace/robot/mecanum
source install/setup.bash

# Launch teleop
ros2 launch mecanum_bringup teleop_keyboard.launch.py
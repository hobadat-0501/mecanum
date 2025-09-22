#!/bin/bash

# Script to launch Mecanum Robot Gazebo Simulation
# Author: dat
# Date: 2025-09-22

echo "=== Starting Mecanum Robot Gazebo Simulation ==="

# Source ROS 2 and the workspace
source /opt/ros/humble/setup.bash
cd /home/dat/workspace/robot/mecanum
source install/setup.bash

# Check if packages are available
echo "Checking available packages..."
ros2 pkg list | grep mecanum

# Launch the complete simulation
echo "Launching Gazebo simulation with all components..."
echo ""
echo "Components included:"
echo "- Gazebo Physics Simulation"
echo "- Robot Model (URDF)"
echo "- Mecanum Kinematics"
echo "- Mecanum Dynamics"
echo "- Sensors (Lidar, IMU)"
echo "- RViz Visualization"
echo ""
echo "To control the robot:"
echo "1. Open a new terminal"
echo "2. Run: ./start_teleop.sh"
echo "3. Follow keyboard instructions"
echo ""
echo "Press Ctrl+C to stop the simulation"
echo ""

# Launch the simulation
ros2 launch mecanum_bringup mecanum_gazebo_complete.launch.py
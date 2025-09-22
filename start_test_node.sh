#!/bin/bash

# Script để chạy node test dynamics
echo "=== Starting Dynamics Test Node ==="
echo ""
echo "This will run automated movement tests to evaluate dynamics performance"
echo "Make sure the simulation is already running!"
echo ""

# Source the workspace
source /opt/ros/humble/setup.bash
cd /home/dat/workspace/robot/mecanum
source install/setup.bash

echo "Starting dynamics test node..."
echo "The robot will perform these movements:"
echo "- Forward motion (5s)"
echo "- Backward motion (5s)" 
echo "- Left strafe (5s)"
echo "- Right strafe (5s)"
echo "- Rotation left (5s)"
echo "- Rotation right (5s)"
echo "- Diagonal motion (5s)"
echo "- Stop (5s)"
echo ""
echo "Watch the terminal for dynamics data and Gazebo for robot movement"
echo "Press Ctrl+C to stop"
echo ""

# Run the test node
ros2 run mecanum_bringup test_dynamics.py
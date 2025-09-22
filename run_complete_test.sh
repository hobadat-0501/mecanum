#!/bin/bash

# Complete Mecanum Dynamics Test Script
echo "=== Complete Mecanum Dynamics Test ==="
echo ""
echo "This script will:"
echo "1. Start Gazebo simulation with dynamics test world"
echo "2. Wait for robot to spawn"
echo "3. Start automated dynamics testing"
echo ""

# Source the workspace
source /opt/ros/humble/setup.bash
cd /home/dat/workspace/robot/mecanum
source install/setup.bash

echo "Starting Gazebo simulation..."
echo "Please wait for the robot to spawn before testing"
echo ""

# Start simulation in background
ros2 launch mecanum_bringup dynamics_test.launch.py &
GAZEBO_PID=$!

# Wait for simulation to start
echo "Waiting 10 seconds for simulation to initialize..."
sleep 10

# Check if Gazebo is still running
if ! kill -0 $GAZEBO_PID 2>/dev/null; then
    echo "Error: Simulation failed to start!"
    exit 1
fi

echo ""
echo "Starting dynamics test node..."
echo "Robot will perform automated movement tests"
echo "Press Ctrl+C to stop testing"
echo ""

# Run test node
ros2 run mecanum_bringup test_dynamics.py

# Clean up
echo ""
echo "Stopping simulation..."
kill $GAZEBO_PID 2>/dev/null
wait $GAZEBO_PID 2>/dev/null

echo "Test completed!"
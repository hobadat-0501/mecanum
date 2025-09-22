#!/bin/bash

# Script để test dynamics của robot mecanum
# Sử dụng thế giới test với các địa hình khác nhau

echo "=== Mecanum Dynamics Testing Script ==="
echo ""
echo "This script will:"
echo "1. Launch Gazebo with dynamics test world"
echo "2. Spawn mecanum robot at start position"
echo "3. Start dynamics calculation nodes"
echo "4. Run automated movement tests"
echo ""

# Source the workspace
source /opt/ros/humble/setup.bash
cd /home/dat/workspace/robot/mecanum
source install/setup.bash

echo "Available test scenarios:"
echo "1. Basic dynamics test world (recommended)"
echo "2. Empty world (simple testing)"
echo "3. Complex world (advanced testing)"
echo ""
read -p "Choose test scenario (1-3): " choice

case $choice in
    1)
        WORLD="dynamics_test.world"
        echo "Selected: Basic dynamics test world"
        ;;
    2)
        WORLD="empty.world" 
        echo "Selected: Empty world"
        ;;
    3)
        WORLD="mecanum_test_world.world"
        echo "Selected: Complex world"
        ;;
    *)
        WORLD="dynamics_test.world"
        echo "Default: Basic dynamics test world"
        ;;
esac

echo ""
echo "Starting dynamics test with world: $WORLD"
echo "Press Ctrl+C to stop the test"
echo ""

# Launch the dynamics test
ros2 launch mecanum_bringup dynamics_test.launch.py world:=$WORLD
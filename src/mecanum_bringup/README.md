# Mecanum Robot Gazebo Simulation

## Mô tả
Package bringup này cung cấp các file launch để chạy toàn bộ hệ thống robot mecanum trên Gazebo với đầy đủ các thành phần:

- **Robot Model**: URDF với các plugin Gazebo
- **Dynamics**: Forward/Inverse dynamics calculations  
- **Kinematics**: Mecanum wheel kinematics
- **Sensors**: Lidar, IMU
- **Visualization**: RViz
- **Control**: Keyboard teleop

## Cài đặt Dependencies

```bash
# Cài đặt Gazebo và các package cần thiết
sudo apt update
sudo apt install ros-humble-gazebo-ros-pkgs
sudo apt install ros-humble-teleop-twist-keyboard
sudo apt install ros-humble-robot-state-publisher
sudo apt install ros-humble-joint-state-publisher
sudo apt install ros-humble-rviz2
```

## Build Project

```bash
cd ~/your_workspace
colcon build
source install/setup.bash
```

## Cách sử dụng

### 1. Chạy simulation hoàn chỉnh

```bash
# Chạy tất cả trong một lệnh (không có teleop)
ros2 launch mecanum_bringup mecanum_gazebo_complete.launch.py

# Hoặc với các tùy chọn
ros2 launch mecanum_bringup mecanum_gazebo_complete.launch.py \
    enable_dynamics:=true \
    enable_rviz:=true \
    x_pose:=0.0 \
    y_pose:=0.0
```

### 2. Chạy teleop riêng biệt

Mở terminal mới và chạy:

```bash
# Terminal mới
ros2 launch mecanum_bringup teleop_keyboard.launch.py
```

### 3. Kiểm tra các topic

```bash
# Kiểm tra các topic đang chạy
ros2 topic list

# Các topic chính:
# /cmd_vel              - Velocity commands
# /odom                 - Odometry
# /scan                 - Lidar data  
# /imu                  - IMU data
# /joint_states         - Joint states
# /robot_description    - Robot model
# /wheel_torque         - Wheel torques (dynamics)
# /robot_acceleration   - Robot accelerations (dynamics)
```

### 4. Test dynamics

```bash
# Test Forward Dynamics (torques -> accelerations)
ros2 topic pub /wheel_torque mecanum_msgs/WheelTorque \
    "{front_left: 2.0, front_right: 2.0, rear_left: 2.0, rear_right: 2.0}"

# Xem gia tốc tính được
ros2 topic echo /robot_acceleration

# Test Inverse Dynamics (accelerations -> torques)  
ros2 topic pub /desired_accel geometry_msgs/Accel \
    "{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.1}}"

# Xem moment xoắn cần thiết
ros2 topic echo /required_torque
```

## Cấu trúc File Launch

### mecanum_gazebo_complete.launch.py
File launch chính để chạy toàn bộ hệ thống:

**Arguments:**
- `use_sim_time`: Sử dụng simulation time (default: true)
- `world`: File world cho Gazebo (default: empty.world)
- `robot_name`: Tên robot (default: mecanum_robot)
- `x_pose`, `y_pose`, `z_pose`: Vị trí khởi tạo robot
- `enable_dynamics`: Bật dynamics node (default: true)
- `enable_rviz`: Bật RViz (default: true)

**Các node được chạy:**
- `robot_state_publisher`: Publish robot model
- `joint_state_publisher`: Publish joint states  
- `gazebo_server`: Gazebo simulation server
- `gazebo_client`: Gazebo GUI client
- `spawn_entity`: Spawn robot vào Gazebo
- `mecanum_kinematics`: Kinematics calculations
- `mecanum_dynamics`: Dynamics calculations (optional)
- `rviz2`: Visualization (optional)

### teleop_keyboard.launch.py
File launch riêng cho keyboard teleop:

```bash
ros2 launch mecanum_bringup teleop_keyboard.launch.py use_sim_time:=true
```

## Kiểm tra và Debug

### 1. Kiểm tra robot model
```bash
# Xem robot description
ros2 topic echo /robot_description --once

# Kiểm tra TF tree
ros2 run tf2_tools view_frames
```

### 2. Kiểm tra sensors
```bash
# Lidar data
ros2 topic echo /scan

# IMU data  
ros2 topic echo /imu

# Odometry
ros2 topic echo /odom
```

### 3. Test movement
```bash
# Manual control
ros2 topic pub /cmd_vel geometry_msgs/Twist \
    "{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.2}}"
```

## Troubleshooting

### Robot không xuất hiện trong Gazebo
- Kiểm tra `/robot_description` topic
- Xem log của `spawn_entity` node
- Đảm bảo URDF file tồn tại

### RViz không hiển thị robot
- Kiểm tra Fixed Frame = "odom" 
- Thêm RobotModel display
- Kiểm tra topic `/robot_description`

### Teleop không hoạt động
- Kiểm tra topic `/cmd_vel`
- Đảm bảo terminal teleop đang focus
- Kiểm tra remapping trong file launch

### Dynamics không hoạt động  
- Kiểm tra `enable_dynamics:=true`
- Xem log của `mecanum_dynamics` node
- Kiểm tra message types đã build đúng chưa

## File Structure

```
mecanum_bringup/
├── CMakeLists.txt
├── package.xml  
├── README.md
└── launch/
    ├── mecanum_gazebo_complete.launch.py    # Main simulation
    ├── gazebo_simulation.launch.py          # Alternative version
    └── teleop_keyboard.launch.py            # Teleop only
```
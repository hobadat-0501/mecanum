# Mecanum Robot Dynamics Testing

## Tổng quan
Hệ thống test dynamics cho robot mecanum được thiết kế để kiểm tra và đánh giá hiệu suất của các tính toán động lực học trên nhiều địa hình khác nhau.

## Thành phần chính

### 1. Thế giới test (Test Worlds)
- **dynamics_test.world**: Thế giới test cơ bản với các địa hình đa dạng
- **mecanum_test_world.world**: Thế giới phức tạp với nhiều thách thức
- **empty.world**: Thế giới đơn giản cho test cơ bản

### 2. Các địa hình test trong dynamics_test.world:
- **Vùng bắt đầu**: Vòng tròn xanh tại (0,0) - vị trí spawn robot
- **Dốc nhẹ**: 10° độ nghiêng - test khả năng leo dốc cơ bản
- **Dốc dựng**: 25° độ nghiêng - test khả năng leo dốc khó
- **Bậc thang**: Các bước với độ cao khác nhau (3cm, 8cm)
- **Vùng băng**: Ma sát thấp (μ=0.05) - test trượt
- **Vùng cao su**: Ma sát cao (μ=1.5) - test bám đường
- **Vật cản tĩnh**: Cột trụ để test va chạm
- **Vật cản động**: Hộp có thể đẩy (nhẹ 1kg, nặng 5kg)
- **Lối đi hẹp**: Test độ chính xác điều khiển
- **Tường zigzag**: Test khả năng cơ động

## Cách sử dụng

### Bước 1: Chạy simulation với thế giới test
```bash
# Option 1: Sử dụng script tự động (khuyến nghị)
./start_dynamics_test.sh

# Option 2: Chạy trực tiếp launch file
ros2 launch mecanum_bringup dynamics_test.launch.py world:=dynamics_test.world
```

### Bước 2: Chạy node test tự động (terminal mới)
```bash
# Option 1: Sử dụng script
./start_test_node.sh

# Option 2: Chạy trực tiếp
ros2 run mecanum_bringup test_dynamics.py
```

### Bước 3: Điều khiển thủ công (tùy chọn)
```bash
# Sử dụng teleop
./start_teleop.sh

# Hoặc chạy trực tiếp
ros2 run mecanum_teleop mecanum_teleop_node
```

## Dữ liệu được theo dõi

### 1. Dynamics Data
- **Wheel Forces**: Lực tác dụng lên từng bánh xe (N)
- **Wheel Torques**: Moment xoắn cần thiết cho từng bánh xe (Nm)
- **Robot Acceleration**: Gia tốc của robot (m/s², rad/s²)

### 2. Sensor Data
- **IMU**: Gia tốc, vận tốc góc, orientation
- **Odometry**: Vị trí, vận tốc của robot
- **Joint States**: Vị trí và vận tốc các bánh xe

### 3. Test Phases (chu kỳ 5 giây mỗi phase)
0. **Forward**: Chuyển động tiến
1. **Backward**: Chuyển động lùi
2. **Left Strafe**: Trượt ngang trái
3. **Right Strafe**: Trượt ngang phải
4. **Rotate Left**: Quay trái
5. **Rotate Right**: Quay phải
6. **Diagonal**: Chuyển động chéo
7. **Stop**: Dừng

## Phân tích kết quả

### Đánh giá hiệu suất dynamics:
1. **Độ chính xác**: So sánh predicted vs actual acceleration
2. **Hiệu quả năng lượng**: Phân tích torque requirements
3. **Stability**: Kiểm tra oscillations trong force outputs
4. **Terrain adaptation**: Hiệu suất trên các bề mặt khác nhau

### Các metrics quan trọng:
- **Force distribution**: Phân bố lực giữa các bánh xe
- **Torque efficiency**: Hiệu quả sử dụng moment xoắn
- **Trajectory accuracy**: Độ chính xác quỹ đạo
- **Response time**: Thời gian phản hồi của hệ thống

## Troubleshooting

### Lỗi thường gặp:
1. **RViz crash**: Bình thường trong WSL, simulation vẫn hoạt động
2. **Missing packages**: Chạy `sudo apt install ros-humble-gazebo-ros-pkgs`
3. **Build errors**: Chạy `colcon build` để rebuild workspace
4. **Permission errors**: Chạy `chmod +x` cho các script files

### Kiểm tra hệ thống:
```bash
# Kiểm tra topics
ros2 topic list | grep -E "(wheel_forces|required_torque|robot_acceleration)"

# Kiểm tra nodes
ros2 node list | grep -E "(dynamics|kinematics)"

# Monitor data
ros2 topic echo /wheel_forces
ros2 topic echo /required_torque
ros2 topic echo /robot_acceleration
```

## Mở rộng

### Thêm test scenarios:
1. Tạo world file mới trong `src/mecanum_description/worlds/`
2. Modify launch file để load world mới
3. Tạo test script cho scenario cụ thể

### Cải thiện dynamics model:
1. Điều chỉnh parameters trong `mecanum_dynamics/src/mecanum_dynamics_node.cpp`
2. Thêm tính năng trong message types (`mecanum_msgs/`)
3. Implement new control algorithms

## Files quan trọng

```
src/
├── mecanum_bringup/
│   ├── launch/dynamics_test.launch.py    # Launch file cho test
│   └── scripts/test_dynamics.py          # Node test tự động
├── mecanum_description/
│   └── worlds/
│       ├── dynamics_test.world           # Thế giới test cơ bản
│       └── mecanum_test_world.world      # Thế giới test phức tạp
├── mecanum_dynamics/                     # Package tính toán dynamics
└── mecanum_kinematics/                   # Package tính toán kinematics

Scripts:
├── start_dynamics_test.sh                # Script chạy simulation
├── start_test_node.sh                    # Script chạy test node
└── start_teleop.sh                       # Script điều khiển thủ công
```
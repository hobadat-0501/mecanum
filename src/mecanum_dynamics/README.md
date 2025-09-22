# Mecanum Dynamics Package

This package implements the dynamics calculations for a mecanum wheel robot, providing both forward and inverse dynamics functionality.

## Features

### Forward Dynamics
- **Input**: Wheel torques (`mecanum_msgs/WheelTorque`)
- **Output**: Robot accelerations (`mecanum_msgs/RobotAcceleration`)
- **Description**: Given the torques applied to each wheel, calculates the resulting linear and angular accelerations of the robot.

### Inverse Dynamics
- **Input**: Desired accelerations (`geometry_msgs/Accel`)
- **Output**: Required wheel torques (`mecanum_msgs/WheelTorque`)
- **Description**: Given desired robot accelerations, calculates the required wheel torques to achieve them.

## Physics Implementation

The dynamics calculations are based on:

1. **Newton's Second Law**: F = ma for translational motion
2. **Euler's Equations**: τ = Iα for rotational motion
3. **Mecanum Wheel Kinematics**: Relating wheel forces to robot body forces
4. **Friction Modeling**: Velocity-dependent friction forces
5. **Coriolis Effects**: Coupling between linear and angular motions

### Robot Model Parameters

- `mass`: Total robot mass (kg)
- `Ixx, Iyy, Izz`: Principal moments of inertia (kg·m²)
- `Ixy, Ixz, Iyz`: Products of inertia (kg·m²)
- `L`: Half-length of the robot (m)
- `W`: Half-width of the robot (m)
- `R`: Wheel radius (m)
- `friction_coeff`: Friction coefficient between wheels and ground

## Topics

### Subscribed Topics

- `/wheel_torque` (`mecanum_msgs/WheelTorque`): Wheel motor torques for forward dynamics
- `/desired_accel` (`geometry_msgs/Accel`): Desired accelerations for inverse dynamics
- `/cmd_vel` (`geometry_msgs/Twist`): Current robot velocity (used for friction calculations)
- `/robot_parameters` (`mecanum_msgs/RobotParameters`): Robot physical parameters

### Published Topics

- `/robot_acceleration` (`mecanum_msgs/RobotAcceleration`): Computed robot accelerations
- `/required_torque` (`mecanum_msgs/WheelTorque`): Required wheel torques for desired motion
- `/wheel_force` (`mecanum_msgs/WheelForce`): Wheel ground contact forces

## Usage

### Basic Launch

```bash
ros2 launch mecanum_dynamics dynamics.launch.py
```

### Forward Dynamics Example

```bash
# Publish wheel torques to see resulting accelerations
ros2 topic pub /wheel_torque mecanum_msgs/WheelTorque "{front_left: 1.0, front_right: 1.0, rear_left: 1.0, rear_right: 1.0}"

# Check computed accelerations
ros2 topic echo /robot_acceleration
```

### Inverse Dynamics Example

```bash
# Publish desired acceleration to get required torques
ros2 topic pub /desired_accel geometry_msgs/Accel "{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.1}}"

# Check required torques
ros2 topic echo /required_torque
```

### Parameter Configuration

```bash
# Update robot parameters
ros2 topic pub /robot_parameters mecanum_msgs/RobotParameters "{mass: 15.0, inertia_zz: 0.25, friction_coeff: 0.9}"
```

## Mathematical Background

### Force Jacobian Matrix

The relationship between wheel forces and robot body forces is:

```
[Fx ]   [1  1  1  1 ] [F_fl]
[Fy ] = [1 -1 -1  1 ] [F_fr]
[Mz ]   [-d  d -d  d] [F_rl]
                      [F_rr]
```

Where:
- `Fx, Fy`: Body forces in x, y directions
- `Mz`: Moment about z-axis
- `F_fl, F_fr, F_rl, F_rr`: Forces from front-left, front-right, rear-left, rear-right wheels
- `d = L + W`: Distance from wheel to robot center

### Dynamics Equations

**Forward Dynamics:**
```
M * a = J_F * F_wheels - F_friction - F_coriolis
```

**Inverse Dynamics:**
```
F_wheels = J_F^+ * (M * a_desired + F_friction + F_coriolis)
```

Where:
- `M`: Inertia matrix
- `a`: Acceleration vector [ax, ay, αz]
- `J_F`: Force Jacobian matrix
- `J_F^+`: Pseudo-inverse of force Jacobian
- `F_friction`: Friction forces
- `F_coriolis`: Coriolis forces

## Dependencies

- ROS 2 (Humble or later)
- Eigen3 library
- `mecanum_msgs` package
- Standard ROS 2 message packages (`geometry_msgs`, `nav_msgs`)

## Building

```bash
cd ~/your_ws
colcon build --packages-select mecanum_dynamics mecanum_msgs
source install/setup.bash
```
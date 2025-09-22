#include "mecanum_dynamics/dynamics.hpp"
#include <cmath>

MecanumDynamics::MecanumDynamics() 
: Node("mecanum_dynamics_node"), velocity_initialized_(false) {
    
    // Initialize default robot parameters (typical values for a small mecanum robot)
    params_.mass = 10.0;           // 10 kg
    params_.Ixx = 0.1;             // kg·m²
    params_.Iyy = 0.1;             // kg·m²
    params_.Izz = 0.15;            // kg·m²
    params_.Ixy = 0.0;             // kg·m²
    params_.Ixz = 0.0;             // kg·m²
    params_.Iyz = 0.0;             // kg·m²
    params_.L = 0.3;               // 30 cm half length
    params_.W = 0.2;               // 20 cm half width
    params_.R = 0.05;              // 5 cm wheel radius
    params_.friction_coeff = 0.8;   // Rubber on concrete
    params_.motor_inertia = 0.001;  // kg·m²
    params_.gear_ratio = 20.0;      // 20:1 gear reduction
    
    current_velocity_ = Eigen::Vector3d::Zero();
    
    // Subscribers
    wheel_torque_sub_ = this->create_subscription<mecanum_msgs::msg::WheelTorque>(
        "wheel_torque", 10, 
        std::bind(&MecanumDynamics::wheelTorqueCallback, this, std::placeholders::_1)
    );
    
    desired_accel_sub_ = this->create_subscription<geometry_msgs::msg::Accel>(
        "desired_accel", 10,
        std::bind(&MecanumDynamics::desiredAccelCallback, this, std::placeholders::_1)
    );
    
    robot_vel_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
        "cmd_vel", 10,
        std::bind(&MecanumDynamics::robotVelCallback, this, std::placeholders::_1)
    );
    
    params_sub_ = this->create_subscription<mecanum_msgs::msg::RobotParameters>(
        "robot_parameters", 10,
        std::bind(&MecanumDynamics::parametersCallback, this, std::placeholders::_1)
    );
    
    // Publishers
    robot_accel_pub_ = this->create_publisher<mecanum_msgs::msg::RobotAcceleration>(
        "robot_acceleration", 10
    );
    
    required_torque_pub_ = this->create_publisher<mecanum_msgs::msg::WheelTorque>(
        "required_torque", 10
    );
    
    wheel_force_pub_ = this->create_publisher<mecanum_msgs::msg::WheelForce>(
        "wheel_force", 10
    );
    
    // Timer for periodic calculations (100 Hz)
    timer_ = this->create_wall_timer(
        std::chrono::milliseconds(10),
        std::bind(&MecanumDynamics::timerCallback, this)
    );
    
    RCLCPP_INFO(this->get_logger(), "Mecanum dynamics node started");
}

void MecanumDynamics::wheelTorqueCallback(const mecanum_msgs::msg::WheelTorque::SharedPtr msg) {
    if (!velocity_initialized_) {
        RCLCPP_WARN(this->get_logger(), "Velocity not initialized, cannot compute dynamics");
        return;
    }
    
    // Convert wheel torques to Eigen vector
    Eigen::Vector4d wheel_torques;
    wheel_torques << msg->front_left, msg->front_right, msg->rear_left, msg->rear_right;
    
    // Compute forward dynamics (torques -> accelerations)
    Eigen::Vector3d acceleration = forwardDynamics(wheel_torques, current_velocity_);
    
    // Publish robot acceleration
    auto accel_msg = mecanum_msgs::msg::RobotAcceleration();
    accel_msg.linear.x = acceleration(0);
    accel_msg.linear.y = acceleration(1);
    accel_msg.angular.z = acceleration(2);
    
    robot_accel_pub_->publish(accel_msg);
}

void MecanumDynamics::desiredAccelCallback(const geometry_msgs::msg::Accel::SharedPtr msg) {
    if (!velocity_initialized_) {
        RCLCPP_WARN(this->get_logger(), "Velocity not initialized, cannot compute inverse dynamics");
        return;
    }
    
    // Convert desired acceleration to Eigen vector
    Eigen::Vector3d desired_accel;
    desired_accel << msg->linear.x, msg->linear.y, msg->angular.z;
    
    // Compute inverse dynamics (accelerations -> torques)
    Eigen::Vector4d required_torques = inverseDynamics(desired_accel, current_velocity_);
    
    // Publish required torques
    auto torque_msg = mecanum_msgs::msg::WheelTorque();
    torque_msg.front_left = required_torques(0);
    torque_msg.front_right = required_torques(1);
    torque_msg.rear_left = required_torques(2);
    torque_msg.rear_right = required_torques(3);
    
    required_torque_pub_->publish(torque_msg);
}

void MecanumDynamics::robotVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg) {
    current_velocity_ << msg->linear.x, msg->linear.y, msg->angular.z;
    velocity_initialized_ = true;
}

void MecanumDynamics::parametersCallback(const mecanum_msgs::msg::RobotParameters::SharedPtr msg) {
    params_.mass = msg->mass;
    params_.Ixx = msg->inertia_xx;
    params_.Iyy = msg->inertia_yy;
    params_.Izz = msg->inertia_zz;
    params_.Ixy = msg->inertia_xy;
    params_.Ixz = msg->inertia_xz;
    params_.Iyz = msg->inertia_yz;
    params_.friction_coeff = msg->friction_coeff;
    
    RCLCPP_INFO(this->get_logger(), "Updated robot parameters: mass=%.2f kg, Izz=%.4f kg·m²", 
                params_.mass, params_.Izz);
}

Eigen::Vector3d MecanumDynamics::forwardDynamics(const Eigen::Vector4d& wheel_torques, 
                                                const Eigen::Vector3d& current_velocity) {
    // Get inertia matrix
    Eigen::Matrix3d M = getInertiaMatrix();
    
    // Get force Jacobian (relates wheel forces to robot body forces)
    Eigen::Matrix<double, 3, 4> J_F = getForceJacobian();
    
    // Convert wheel torques to wheel forces
    Eigen::Vector4d wheel_forces = wheel_torques / params_.R;
    
    // Compute body forces from wheel forces
    Eigen::Vector3d body_forces = J_F * wheel_forces;
    
    // Compute friction and Coriolis forces
    Eigen::Vector3d friction_forces = computeFrictionForces(current_velocity);
    Eigen::Vector3d coriolis_forces = computeCoriolisForces(current_velocity);
    
    // Apply Newton's second law: M * a = F_applied - F_friction - F_coriolis
    Eigen::Vector3d net_forces = body_forces - friction_forces - coriolis_forces;
    Eigen::Vector3d acceleration = M.inverse() * net_forces;
    
    return acceleration;
}

Eigen::Vector4d MecanumDynamics::inverseDynamics(const Eigen::Vector3d& desired_acceleration,
                                                const Eigen::Vector3d& current_velocity) {
    // Get inertia matrix
    Eigen::Matrix3d M = getInertiaMatrix();
    
    // Get force Jacobian (relates wheel forces to robot body forces)
    Eigen::Matrix<double, 3, 4> J_F = getForceJacobian();
    
    // Compute friction and Coriolis forces
    Eigen::Vector3d friction_forces = computeFrictionForces(current_velocity);
    Eigen::Vector3d coriolis_forces = computeCoriolisForces(current_velocity);
    
    // Compute required body forces: F = M * a + F_friction + F_coriolis
    Eigen::Vector3d required_body_forces = M * desired_acceleration + friction_forces + coriolis_forces;
    
    // Use pseudo-inverse to find wheel forces (over-actuated system)
    Eigen::Matrix<double, 4, 3> J_F_pinv = J_F.completeOrthogonalDecomposition().pseudoInverse();
    Eigen::Vector4d wheel_forces = J_F_pinv * required_body_forces;
    
    // Convert wheel forces to wheel torques
    Eigen::Vector4d wheel_torques = wheel_forces * params_.R;
    
    return wheel_torques;
}

Eigen::Matrix3d MecanumDynamics::getInertiaMatrix() const {
    Eigen::Matrix3d M;
    M << params_.mass, 0, 0,
         0, params_.mass, 0,
         0, 0, params_.Izz;
    return M;
}

Eigen::Matrix<double, 3, 4> MecanumDynamics::getForceJacobian() const {
    // Force Jacobian for mecanum wheels
    // Relates wheel forces [F_fl, F_fr, F_rl, F_rr] to body forces [Fx, Fy, Mz]
    Eigen::Matrix<double, 3, 4> J_F;
    
    // Front Left wheel
    J_F(0, 0) = 1.0;                          // Fx
    J_F(1, 0) = -1.0;                         // Fy  
    J_F(2, 0) = -(params_.L + params_.W);     // Mz
    
    // Front Right wheel
    J_F(0, 1) = 1.0;                          // Fx
    J_F(1, 1) = 1.0;                          // Fy
    J_F(2, 1) = (params_.L + params_.W);      // Mz
    
    // Rear Left wheel
    J_F(0, 2) = 1.0;                          // Fx
    J_F(1, 2) = 1.0;                          // Fy
    J_F(2, 2) = -(params_.L + params_.W);     // Mz
    
    // Rear Right wheel
    J_F(0, 3) = 1.0;                          // Fx
    J_F(1, 3) = -1.0;                         // Fy
    J_F(2, 3) = (params_.L + params_.W);      // Mz
    
    return J_F;
}

Eigen::Vector3d MecanumDynamics::computeFrictionForces(const Eigen::Vector3d& velocity) const {
    // Simple velocity-proportional friction model
    double linear_friction_coeff = params_.friction_coeff * params_.mass * 9.81 * 0.1; // 10% of weight
    double angular_friction_coeff = params_.friction_coeff * params_.Izz * 0.5;
    
    Eigen::Vector3d friction_forces;
    friction_forces << -linear_friction_coeff * velocity(0),
                      -linear_friction_coeff * velocity(1),
                      -angular_friction_coeff * velocity(2);
    
    return friction_forces;
}

Eigen::Vector3d MecanumDynamics::computeCoriolisForces(const Eigen::Vector3d& velocity) const {
    // For a planar mobile robot, Coriolis forces are typically small
    // In a more complex 3D case, this would include gyroscopic effects
    Eigen::Vector3d coriolis_forces = Eigen::Vector3d::Zero();
    
    // Simple gyroscopic effect for angular motion
    if (std::abs(velocity(2)) > 0.01) {
        // Small coupling between linear and angular motion
        coriolis_forces(0) = -0.01 * params_.mass * velocity(1) * velocity(2);
        coriolis_forces(1) = 0.01 * params_.mass * velocity(0) * velocity(2);
    }
    
    return coriolis_forces;
}

void MecanumDynamics::timerCallback() {
    // Periodic calculations can be added here if needed
    // For example, publishing current state estimates or diagnostics
}
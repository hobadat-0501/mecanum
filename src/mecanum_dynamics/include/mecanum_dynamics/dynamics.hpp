#pragma once

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "geometry_msgs/msg/accel.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "mecanum_msgs/msg/wheel_velocity.hpp"
#include "mecanum_msgs/msg/wheel_force.hpp"
#include "mecanum_msgs/msg/wheel_torque.hpp"
#include "mecanum_msgs/msg/robot_acceleration.hpp"
#include "mecanum_msgs/msg/robot_parameters.hpp"
#include <Eigen/Dense>

/**
 * @brief Mecanum wheel robot dynamics calculation class
 * 
 * This class implements forward and inverse dynamics for a mecanum wheel robot.
 * Forward dynamics: Given forces/torques, compute accelerations
 * Inverse dynamics: Given desired accelerations, compute required forces/torques
 */
class MecanumDynamics : public rclcpp::Node {
public:
    MecanumDynamics();
    
    // Robot physical parameters
    struct RobotParams {
        double mass;           // Total mass (kg)
        double Ixx, Iyy, Izz; // Principal moments of inertia (kg·m²)
        double Ixy, Ixz, Iyz; // Products of inertia (kg·m²)
        double L, W;          // Half length and half width (m)
        double R;             // Wheel radius (m)
        double friction_coeff; // Friction coefficient
        double motor_inertia; // Motor rotor inertia (kg·m²)
        double gear_ratio;    // Gear reduction ratio
    };

private:
    // Callback functions
    void wheelTorqueCallback(const mecanum_msgs::msg::WheelTorque::SharedPtr msg);
    void desiredAccelCallback(const geometry_msgs::msg::Accel::SharedPtr msg);
    void robotVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg);
    void parametersCallback(const mecanum_msgs::msg::RobotParameters::SharedPtr msg);
    
    // Dynamics calculations
    Eigen::Vector3d forwardDynamics(const Eigen::Vector4d& wheel_torques, 
                                   const Eigen::Vector3d& current_velocity);
    Eigen::Vector4d inverseDynamics(const Eigen::Vector3d& desired_acceleration,
                                   const Eigen::Vector3d& current_velocity);
    
    // Utility functions
    Eigen::Matrix3d getInertiaMatrix() const;
    Eigen::Matrix<double, 3, 4> getForceJacobian() const;
    Eigen::Vector3d computeFrictionForces(const Eigen::Vector3d& velocity) const;
    Eigen::Vector3d computeCoriolisForces(const Eigen::Vector3d& velocity) const;
    
    // Publishers and subscribers
    rclcpp::Subscription<mecanum_msgs::msg::WheelTorque>::SharedPtr wheel_torque_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Accel>::SharedPtr desired_accel_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr robot_vel_sub_;
    rclcpp::Subscription<mecanum_msgs::msg::RobotParameters>::SharedPtr params_sub_;
    
    rclcpp::Publisher<mecanum_msgs::msg::RobotAcceleration>::SharedPtr robot_accel_pub_;
    rclcpp::Publisher<mecanum_msgs::msg::WheelTorque>::SharedPtr required_torque_pub_;
    rclcpp::Publisher<mecanum_msgs::msg::WheelForce>::SharedPtr wheel_force_pub_;
    
    // Robot parameters
    RobotParams params_;
    
    // Current state
    Eigen::Vector3d current_velocity_;
    bool velocity_initialized_;
    
    // Timer for periodic calculations
    rclcpp::TimerBase::SharedPtr timer_;
    void timerCallback();
};
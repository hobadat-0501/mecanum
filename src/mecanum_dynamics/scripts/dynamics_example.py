#!/usr/bin/env python3
"""
Example script demonstrating mecanum dynamics functionality.
This script shows how to use both forward and inverse dynamics.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Accel, Twist
from mecanum_msgs.msg import WheelTorque, RobotAcceleration, RobotParameters
import time

class DynamicsExample(Node):
    def __init__(self):
        super().__init__('dynamics_example')
        
        # Publishers
        self.wheel_torque_pub = self.create_publisher(WheelTorque, 'wheel_torque', 10)
        self.desired_accel_pub = self.create_publisher(Accel, 'desired_accel', 10)
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.params_pub = self.create_publisher(RobotParameters, 'robot_parameters', 10)
        
        # Subscribers
        self.accel_sub = self.create_subscription(
            RobotAcceleration, 'robot_acceleration', 
            self.accel_callback, 10
        )
        self.torque_sub = self.create_subscription(
            WheelTorque, 'required_torque',
            self.torque_callback, 10
        )
        
        # Timer for examples
        self.timer = self.create_timer(2.0, self.run_examples)
        self.example_step = 0
        
        self.get_logger().info("Dynamics example node started")
    
    def accel_callback(self, msg):
        self.get_logger().info(
            f"Robot Acceleration - Linear: [{msg.linear.x:.3f}, {msg.linear.y:.3f}], "
            f"Angular: {msg.angular.z:.3f}"
        )
    
    def torque_callback(self, msg):
        self.get_logger().info(
            f"Required Torques - FL: {msg.front_left:.3f}, FR: {msg.front_right:.3f}, "
            f"RL: {msg.rear_left:.3f}, RR: {msg.rear_right:.3f}"
        )
    
    def run_examples(self):
        if self.example_step == 0:
            self.get_logger().info("=== Example 1: Setting robot parameters ===")
            self.publish_robot_parameters()
            
        elif self.example_step == 1:
            self.get_logger().info("=== Example 2: Forward dynamics - Equal wheel torques ===")
            self.publish_equal_wheel_torques()
            
        elif self.example_step == 2:
            self.get_logger().info("=== Example 3: Forward dynamics - Turning torques ===")
            self.publish_turning_torques()
            
        elif self.example_step == 3:
            self.get_logger().info("=== Example 4: Inverse dynamics - Forward acceleration ===")
            self.publish_forward_acceleration()
            
        elif self.example_step == 4:
            self.get_logger().info("=== Example 5: Inverse dynamics - Rotation acceleration ===")
            self.publish_rotation_acceleration()
            
        elif self.example_step == 5:
            self.get_logger().info("=== Example 6: Inverse dynamics - Combined motion ===")
            self.publish_combined_acceleration()
            
        self.example_step += 1
        
        if self.example_step > 6:
            self.get_logger().info("=== All examples completed ===")
            self.example_step = 1  # Restart examples
    
    def publish_robot_parameters(self):
        """Publish example robot parameters"""
        msg = RobotParameters()
        msg.mass = 12.0
        msg.inertia_xx = 0.08
        msg.inertia_yy = 0.12
        msg.inertia_zz = 0.18
        msg.inertia_xy = 0.0
        msg.inertia_xz = 0.0
        msg.inertia_yz = 0.0
        msg.friction_coeff = 0.85
        
        self.params_pub.publish(msg)
        self.get_logger().info(f"Published robot parameters: mass={msg.mass} kg, Izz={msg.inertia_zz} kg·m²")
    
    def publish_equal_wheel_torques(self):
        """Forward dynamics: equal torques on all wheels (forward motion)"""
        # First publish current velocity (zero for this example)
        vel_msg = Twist()
        vel_msg.linear.x = 0.0
        vel_msg.linear.y = 0.0
        vel_msg.angular.z = 0.0
        self.cmd_vel_pub.publish(vel_msg)
        
        # Then publish wheel torques
        msg = WheelTorque()
        msg.front_left = 2.0
        msg.front_right = 2.0
        msg.rear_left = 2.0
        msg.rear_right = 2.0
        
        self.wheel_torque_pub.publish(msg)
        self.get_logger().info("Published equal wheel torques (2.0 N·m each)")
    
    def publish_turning_torques(self):
        """Forward dynamics: torques for pure rotation"""
        vel_msg = Twist()
        vel_msg.linear.x = 0.0
        vel_msg.linear.y = 0.0
        vel_msg.angular.z = 0.0
        self.cmd_vel_pub.publish(vel_msg)
        
        msg = WheelTorque()
        msg.front_left = -1.0
        msg.front_right = 1.0
        msg.rear_left = -1.0
        msg.rear_right = 1.0
        
        self.wheel_torque_pub.publish(msg)
        self.get_logger().info("Published turning torques (±1.0 N·m)")
    
    def publish_forward_acceleration(self):
        """Inverse dynamics: desired forward acceleration"""
        vel_msg = Twist()
        vel_msg.linear.x = 1.0  # Current forward velocity
        vel_msg.linear.y = 0.0
        vel_msg.angular.z = 0.0
        self.cmd_vel_pub.publish(vel_msg)
        
        msg = Accel()
        msg.linear.x = 0.5  # 0.5 m/s² forward
        msg.linear.y = 0.0
        msg.linear.z = 0.0
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = 0.0
        
        self.desired_accel_pub.publish(msg)
        self.get_logger().info("Published desired forward acceleration (0.5 m/s²)")
    
    def publish_rotation_acceleration(self):
        """Inverse dynamics: desired rotational acceleration"""
        vel_msg = Twist()
        vel_msg.linear.x = 0.0
        vel_msg.linear.y = 0.0
        vel_msg.angular.z = 0.2  # Current rotation
        self.cmd_vel_pub.publish(vel_msg)
        
        msg = Accel()
        msg.linear.x = 0.0
        msg.linear.y = 0.0
        msg.linear.z = 0.0
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = 1.0  # 1.0 rad/s² rotation
        
        self.desired_accel_pub.publish(msg)
        self.get_logger().info("Published desired rotational acceleration (1.0 rad/s²)")
    
    def publish_combined_acceleration(self):
        """Inverse dynamics: combined linear and angular acceleration"""
        vel_msg = Twist()
        vel_msg.linear.x = 0.5
        vel_msg.linear.y = 0.2
        vel_msg.angular.z = 0.1
        self.cmd_vel_pub.publish(vel_msg)
        
        msg = Accel()
        msg.linear.x = 0.3   # Forward acceleration
        msg.linear.y = -0.1  # Lateral acceleration
        msg.linear.z = 0.0
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = 0.5  # Rotational acceleration
        
        self.desired_accel_pub.publish(msg)
        self.get_logger().info("Published combined acceleration (0.3, -0.1, 0.5)")

def main(args=None):
    rclpy.init(args=args)
    
    node = DynamicsExample()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
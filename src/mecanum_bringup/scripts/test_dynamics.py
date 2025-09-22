#!/usr/bin/env python3
"""
Script để test dynamics của robot mecanum trên các địa hình khác nhau
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from mecanum_msgs.msg import WheelForce, WheelTorque, RobotAcceleration
from sensor_msgs.msg import Imu
from nav_msgs.msg import Odometry
import time
import math

class DynamicsTestNode(Node):
    def __init__(self):
        super().__init__('dynamics_test_node')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Subscribers
        self.wheel_force_sub = self.create_subscription(
            WheelForce, '/wheel_forces', self.wheel_force_callback, 10)
        self.wheel_torque_sub = self.create_subscription(
            WheelTorque, '/required_torque', self.wheel_torque_callback, 10)
        self.accel_sub = self.create_subscription(
            RobotAcceleration, '/robot_acceleration', self.acceleration_callback, 10)
        self.imu_sub = self.create_subscription(
            Imu, '/imu', self.imu_callback, 10)
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        
        # Data storage
        self.current_forces = None
        self.current_torques = None
        self.current_acceleration = None
        self.current_imu = None
        self.current_odom = None
        
        # Test timer
        self.test_timer = self.create_timer(0.1, self.test_loop)
        self.test_phase = 0
        self.test_start_time = time.time()
        self.phase_duration = 5.0  # seconds per test phase
        
        self.get_logger().info("Dynamics Test Node started!")
        self.get_logger().info("Test phases:")
        self.get_logger().info("0: Forward motion")
        self.get_logger().info("1: Backward motion") 
        self.get_logger().info("2: Left strafe")
        self.get_logger().info("3: Right strafe")
        self.get_logger().info("4: Rotation left")
        self.get_logger().info("5: Rotation right")
        self.get_logger().info("6: Diagonal motion")
        self.get_logger().info("7: Stop")
        
    def wheel_force_callback(self, msg):
        self.current_forces = msg
        
    def wheel_torque_callback(self, msg):
        self.current_torques = msg
        
    def acceleration_callback(self, msg):
        self.current_acceleration = msg
        
    def imu_callback(self, msg):
        self.current_imu = msg
        
    def odom_callback(self, msg):
        self.current_odom = msg
    
    def test_loop(self):
        current_time = time.time()
        elapsed_time = current_time - self.test_start_time
        
        # Switch test phase every phase_duration seconds
        if elapsed_time > self.phase_duration:
            self.test_phase += 1
            self.test_start_time = current_time
            
            if self.test_phase > 7:
                self.test_phase = 0  # Reset to start
                
            self.get_logger().info(f"Switching to test phase {self.test_phase}")
        
        # Execute current test phase
        twist_msg = Twist()
        
        if self.test_phase == 0:  # Forward
            twist_msg.linear.x = 0.5
        elif self.test_phase == 1:  # Backward
            twist_msg.linear.x = -0.5
        elif self.test_phase == 2:  # Left strafe
            twist_msg.linear.y = 0.5
        elif self.test_phase == 3:  # Right strafe
            twist_msg.linear.y = -0.5
        elif self.test_phase == 4:  # Rotate left
            twist_msg.angular.z = 0.5
        elif self.test_phase == 5:  # Rotate right
            twist_msg.angular.z = -0.5
        elif self.test_phase == 6:  # Diagonal
            twist_msg.linear.x = 0.3
            twist_msg.linear.y = 0.3
        else:  # Stop
            pass  # All zeros
            
        self.cmd_vel_pub.publish(twist_msg)
        
        # Print dynamics data every second
        if int(elapsed_time) != int(elapsed_time - 0.1):
            self.print_dynamics_info()
    
    def print_dynamics_info(self):
        self.get_logger().info(f"=== Test Phase {self.test_phase} ===")
        
        if self.current_forces:
            self.get_logger().info(f"Wheel Forces - FL: {self.current_forces.front_left:.3f}, "
                                 f"FR: {self.current_forces.front_right:.3f}, "
                                 f"RL: {self.current_forces.rear_left:.3f}, "
                                 f"RR: {self.current_forces.rear_right:.3f}")
        
        if self.current_torques:
            self.get_logger().info(f"Wheel Torques - FL: {self.current_torques.front_left:.3f}, "
                                 f"FR: {self.current_torques.front_right:.3f}, "
                                 f"RL: {self.current_torques.rear_left:.3f}, "
                                 f"RR: {self.current_torques.rear_right:.3f}")
        
        if self.current_acceleration:
            self.get_logger().info(f"Acceleration - X: {self.current_acceleration.linear_x:.3f}, "
                                 f"Y: {self.current_acceleration.linear_y:.3f}, "
                                 f"Z: {self.current_acceleration.angular_z:.3f}")
        
        if self.current_imu:
            # Convert quaternion to yaw for easier reading
            quat = self.current_imu.orientation
            yaw = math.atan2(2.0 * (quat.w * quat.z + quat.x * quat.y),
                           1.0 - 2.0 * (quat.y * quat.y + quat.z * quat.z))
            self.get_logger().info(f"IMU - Yaw: {math.degrees(yaw):.1f}°")
        
        if self.current_odom:
            pos = self.current_odom.pose.pose.position
            self.get_logger().info(f"Position - X: {pos.x:.3f}, Y: {pos.y:.3f}")
        
        self.get_logger().info("---")

def main(args=None):
    rclpy.init(args=args)
    node = DynamicsTestNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
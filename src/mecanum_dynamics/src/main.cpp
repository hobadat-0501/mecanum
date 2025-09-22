#include "mecanum_dynamics/dynamics.hpp"

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    
    auto node = std::make_shared<MecanumDynamics>();
    
    RCLCPP_INFO(node->get_logger(), "Starting mecanum dynamics node...");
    
    rclcpp::spin(node);
    
    rclcpp::shutdown();
    return 0;
}
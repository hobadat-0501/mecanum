from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='mecanum_dynamics',
            executable='mecanum_dynamics_node',
            name='mecanum_dynamics',
            output='screen',
            parameters=[{
                # You can override default parameters here
                # 'mass': 15.0,
                # 'Izz': 0.2,
            }]
        ),
    ])
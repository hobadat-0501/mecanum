from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch.conditions import IfCondition

def generate_launch_description():
    
    # Package path
    mecanum_dynamics_share = FindPackageShare('mecanum_dynamics')
    
    # Declare launch arguments
    config_file_arg = DeclareLaunchArgument(
        'config_file',
        default_value=PathJoinSubstitution([
            mecanum_dynamics_share, 'config', 'robot_params.yaml'
        ]),
        description='Path to robot parameters configuration file'
    )
    
    run_example_arg = DeclareLaunchArgument(
        'run_example',
        default_value='false',
        description='Whether to run the dynamics example script'
    )
    
    return LaunchDescription([
        config_file_arg,
        run_example_arg,
        
        # Main dynamics node with configuration
        Node(
            package='mecanum_dynamics',
            executable='mecanum_dynamics_node',
            name='mecanum_dynamics',
            output='screen',
            parameters=[LaunchConfiguration('config_file')]
        ),
        
        # Optional example script
        Node(
            package='mecanum_dynamics',
            executable='dynamics_example.py',
            name='dynamics_example',
            output='screen',
            condition=IfCondition(LaunchConfiguration('run_example'))
        ),
    ])
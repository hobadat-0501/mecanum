from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition

def generate_launch_description():
    
    # Declare launch arguments
    run_example_arg = DeclareLaunchArgument(
        'run_example',
        default_value='false',
        description='Whether to run the dynamics example script'
    )
    
    return LaunchDescription([
        run_example_arg,
        
        # Main dynamics node
        Node(
            package='mecanum_dynamics',
            executable='mecanum_dynamics_node',
            name='mecanum_dynamics',
            output='screen',
            parameters=[{
                # Default robot parameters - can be overridden
                'mass': 10.0,
                'Ixx': 0.1,
                'Iyy': 0.1,
                'Izz': 0.15,
                'L': 0.3,
                'W': 0.2,
                'R': 0.05,
                'friction_coeff': 0.8,
            }]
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
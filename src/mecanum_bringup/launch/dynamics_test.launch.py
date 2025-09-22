#!/usr/bin/env python3
import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Package directories
    mecanum_description_dir = get_package_share_directory('mecanum_description')
    
    # URDF file path
    urdf_file = os.path.join(mecanum_description_dir, 'urdf', 'mecanum_robot_gazebo.urdf.xacro')
    
    # Declare arguments
    world_file_arg = DeclareLaunchArgument(
        'world',
        default_value='dynamics_test.world',
        description='World file name'
    )
    
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation time'
    )
    
    robot_name_arg = DeclareLaunchArgument(
        'robot_name',
        default_value='mecanum_robot',
        description='Name of the robot'
    )
    
    x_pose_arg = DeclareLaunchArgument('x_pos', default_value='0.0')
    y_pose_arg = DeclareLaunchArgument('y_pos', default_value='0.0')
    z_pose_arg = DeclareLaunchArgument('z_pos', default_value='0.15')
    yaw_arg = DeclareLaunchArgument('yaw', default_value='0.0')
    
    # Paths
    gazebo_ros = FindPackageShare('gazebo_ros')
    mecanum_description = FindPackageShare('mecanum_description')
    
    # World file path
    world_file = PathJoinSubstitution([
        mecanum_description,
        'worlds',
        LaunchConfiguration('world')
    ])
    
    # Robot description
    robot_description = Command([
        'xacro ', urdf_file,
        ' use_sim_time:=', LaunchConfiguration('use_sim_time')
    ])
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Joint state publisher
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Start Gazebo with our world
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            gazebo_ros, '/launch/gazebo.launch.py'
        ]),
        launch_arguments={
            'world': world_file,
            'verbose': 'true'
        }.items()
    )
    
    # Spawn robot in Gazebo
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_mecanum_robot',
        output='screen',
        arguments=[
            '-entity', LaunchConfiguration('robot_name'),
            '-topic', 'robot_description',
            '-x', LaunchConfiguration('x_pos'),
            '-y', LaunchConfiguration('y_pos'),
            '-z', LaunchConfiguration('z_pos'),
            '-Y', LaunchConfiguration('yaw')
        ],
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Mecanum kinematics node
    mecanum_kinematics = Node(
        package='mecanum_kinematics',
        executable='mecanum_kinematics_node',
        name='mecanum_kinematics_node',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Mecanum dynamics node
    mecanum_dynamics = Node(
        package='mecanum_dynamics',
        executable='mecanum_dynamics_node', 
        name='mecanum_dynamics_node',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    return LaunchDescription([
        world_file_arg,
        use_sim_time_arg,
        robot_name_arg,
        x_pose_arg,
        y_pose_arg,
        z_pose_arg,
        yaw_arg,
        robot_state_publisher,
        joint_state_publisher,
        gazebo,
        spawn_robot,
        mecanum_kinematics,
        mecanum_dynamics
    ])
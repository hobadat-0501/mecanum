import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Package directories
    mecanum_description_dir = get_package_share_directory('mecanum_description')
    mecanum_bringup_dir = get_package_share_directory('mecanum_bringup')
    gazebo_ros_dir = get_package_share_directory('gazebo_ros')
    
    # URDF file path
    urdf_file = os.path.join(mecanum_description_dir, 'urdf', 'mecanum_robot_gazebo.urdf.xacro')
    
    # Launch arguments
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation time'
    )
    
    world_arg = DeclareLaunchArgument(
        'world',
        default_value='empty.world',
        description='World file to load in Gazebo'
    )
    
    robot_name_arg = DeclareLaunchArgument(
        'robot_name',
        default_value='mecanum_robot',
        description='Name of the robot'
    )
    
    x_pose_arg = DeclareLaunchArgument(
        'x_pose',
        default_value='0.0',
        description='Initial x position of the robot'
    )
    
    y_pose_arg = DeclareLaunchArgument(
        'y_pose', 
        default_value='0.0',
        description='Initial y position of the robot'
    )
    
    z_pose_arg = DeclareLaunchArgument(
        'z_pose',
        default_value='0.05',
        description='Initial z position of the robot'
    )
    
    enable_dynamics_arg = DeclareLaunchArgument(
        'enable_dynamics',
        default_value='true',
        description='Enable mecanum dynamics node'
    )
    
    enable_teleop_arg = DeclareLaunchArgument(
        'enable_teleop',
        default_value='true', 
        description='Enable keyboard teleop'
    )
    
    # Robot description
    robot_description_content = ExecuteProcess(
        cmd=['xacro', urdf_file],
        output='screen'
    )
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'robot_description': robot_description_content
        }]
    )
    
    # Joint state publisher
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Gazebo server
    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gzserver.launch.py'
            ])
        ]),
        launch_arguments={
            'world': LaunchConfiguration('world'),
            'verbose': 'false',
            'pause': 'false'
        }.items()
    )
    
    # Gazebo client
    gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gzclient.launch.py'
            ])
        ])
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
            '-x', LaunchConfiguration('x_pose'),
            '-y', LaunchConfiguration('y_pose'),
            '-z', LaunchConfiguration('z_pose')
        ],
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Mecanum kinematics node
    mecanum_kinematics = Node(
        package='mecanum_kinematics',
        executable='mecanum_kinematics_node',
        name='mecanum_kinematics',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    # Mecanum dynamics node (conditional)
    mecanum_dynamics = Node(
        package='mecanum_dynamics', 
        executable='mecanum_dynamics_node',
        name='mecanum_dynamics',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }],
        condition=IfCondition(LaunchConfiguration('enable_dynamics'))
    )
    
    # Keyboard teleop (conditional)
    teleop_keyboard = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='teleop_keyboard',
        output='screen',
        prefix='xterm -e',
        condition=IfCondition(LaunchConfiguration('enable_teleop'))
    )
    
    # RViz for visualization
    rviz_config_file = PathJoinSubstitution([
        FindPackageShare('mecanum_description'),
        'rviz',
        'gazebo_simulation.rviz'
    ])
    
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )
    
    return LaunchDescription([
        # Launch arguments
        use_sim_time_arg,
        world_arg,
        robot_name_arg,
        x_pose_arg,
        y_pose_arg,
        z_pose_arg,
        enable_dynamics_arg,
        enable_teleop_arg,
        
        # Nodes and processes
        robot_state_publisher,
        joint_state_publisher,
        gazebo_server,
        gazebo_client,
        spawn_robot,
        mecanum_kinematics,
        mecanum_dynamics,
        teleop_keyboard,
        rviz2
    ])
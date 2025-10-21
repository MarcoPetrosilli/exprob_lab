from launch import LaunchDescription
from launch.actions import ExecuteProcess, DeclareLaunchArgument
from launch_ros.actions import Node
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import xacro
import os


def generate_launch_description():
    pkg_erl1 = get_package_share_directory('erl1')
    #urdf_file_path = os.path.join(pkg_erl1, 'urdf', 'erl1.urdf')
    world_file_path = os.path.join(pkg_erl1, 'worlds', 'my_world.sdf')

    #with open(urdf_file_path, 'r') as infp:
    #    robot_description_config = infp.read()
    
    xacro_file = os.path.join(pkg_erl1, 'urdf', 'erl1.urdf')
    robot_description_config = xacro.process_file(xacro_file).toxml()

    # Avvia Gazebo come processo di sistema
    world_file = os.path.join(pkg_erl1, 'worlds', 'my_world.sdf')
    os.environ['GAZEBO_MODEL_PATH'] = '/usr/share/gazebo-11/models:' + os.path.join(pkg_erl1, 'models')
    os.environ['GAZEBO_RESOURCE_PATH'] = '/usr/share/gazebo-11:' + pkg_erl1  # include share/erl1 per materiali

    gazebo = ExecuteProcess(
        cmd=['gazebo', '--verbose', world_file, '-s', 'libgazebo_ros_factory.so'],
        output='screen'
    )

    # Robot state publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description_config, 'use_sim_time': True}],
        output='screen'
    )

    # Joint state publisher
    joint_state_publisher_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher',
        output='screen'
    )

    # Spawn del robot
    spawn_urdf_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'my_robot',
            '-topic', 'robot_description',
            '-x', '5.0', '-y', '0.0', '-z', '0.5'
        ],
        remappings=[
            ('cmd_vel', '/my_robot/cmd_vel'),
            ('odom', '/my_robot/odom')
        ],
        output='screen'
    )

    # RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', os.path.join(pkg_erl1, 'rviz', 'urdf.rviz')],
        condition=IfCondition(LaunchConfiguration('rviz')),
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    ld = LaunchDescription()
    ld.add_action(DeclareLaunchArgument('rviz', default_value='true'))
    ld.add_action(gazebo)
    ld.add_action(joint_state_publisher_node)
    ld.add_action(robot_state_publisher_node)
    ld.add_action(spawn_urdf_node)
    ld.add_action(rviz_node)

    return ld


from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def launch_setup(context, *args, **kwargs):
    pkg_erl1 = FindPackageShare('erl1').perform(context)
    model_path = PathJoinSubstitution([pkg_erl1, 'urdf', 'erl1.urdf']).perform(context)
    rviz_config_path = PathJoinSubstitution([pkg_erl1, 'rviz', 'urdf.rviz']).perform(context)

    # Legge il contenuto del file URDF
    with open(model_path, 'r') as infp:
        robot_desc = infp.read()

    # joint_state_publisher_gui
    joint_state_publisher = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen'
    )

    # robot_state_publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc}],
        output='screen'
    )

    # RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    return [joint_state_publisher, robot_state_publisher, rviz]

def generate_launch_description():
    return LaunchDescription([
        OpaqueFunction(function=launch_setup)
    ])


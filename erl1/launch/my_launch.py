import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, TextSubstitution


def generate_launch_description():
    # Dichiarazione argomento "world"
    world_arg = DeclareLaunchArgument(
        'world',
        default_value='my_world.sdf',
        description='Nome del file world di Gazebo da caricare'
    )

    # Directory dei pacchetti
    pkg_erl1 = get_package_share_directory('erl1')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    # Path ai modelli Gazebo (aggiunta a GAZEBO_MODEL_PATH)
    gazebo_models_path = "/home/ubuntu/gazebo_models"
    if "GAZEBO_MODEL_PATH" in os.environ:
        os.environ["GAZEBO_MODEL_PATH"] += os.pathsep + gazebo_models_path
    else:
        os.environ["GAZEBO_MODEL_PATH"] = gazebo_models_path

    # Path al world
    world_path = PathJoinSubstitution([
        pkg_erl1,
        'worlds',
        LaunchConfiguration('world')
    ])

    # Include del launch file di gazebo_ros (per Gazebo Classic)
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': world_path,
            'verbose': 'true'  # puoi toglierlo o mettere 'false'
        }.items()
    )

    # Creazione LaunchDescription
    ld = LaunchDescription()
    ld.add_action(world_arg)
    ld.add_action(gazebo_launch)

    return ld

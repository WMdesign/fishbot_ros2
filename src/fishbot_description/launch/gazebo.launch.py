import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_name_in_model = 'fishbot'
    package_name = 'fishbot_description'
    urdf_name = "fishbot_gazebo.urdf"

    ld = LaunchDescription()
    pkg_share = FindPackageShare(package=package_name).find(package_name)
    urdf_model_path = os.path.join(pkg_share, f'urdf/{urdf_name}')
    gazebo_world_path = os.path.join(pkg_share, 'world/fishbot.world')
    gazebo_ros_share = FindPackageShare(package='gazebo_ros').find('gazebo_ros')

    with open(urdf_model_path, 'r', encoding='utf-8') as f:
        robot_description = f.read()

    # 1. 启动 Gazebo 并加载自定义地图
    start_gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': gazebo_world_path,
            'verbose': 'true'
        }.items()
    )

    # 2. 延迟 5 秒生成机器人模型
    spawn_entity_cmd = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', robot_name_in_model, '-file', urdf_model_path],
        output='screen'
    )
    delayed_spawn = TimerAction(
        period=5.0,
        actions=[spawn_entity_cmd]
    )

    # 3. 启动 robot_state_publisher
    start_robot_state_publisher_cmd = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    # 4. 启动 RViz2
    start_rviz_cmd = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    ld.add_action(start_gazebo_cmd)
    ld.add_action(delayed_spawn)
    ld.add_action(start_robot_state_publisher_cmd)
    #ld.add_action(start_rviz_cmd)

    return ld
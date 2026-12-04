import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # 1. 定位功能包路径与默认配置
    fishbot_navigation2_dir = get_package_share_directory('fishbot_navigation2')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    rviz_config_dir = os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')

    # 2. 声明启动参数（地图、仿真时间、Nav2 参数文件）
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    map_yaml_path = LaunchConfiguration(
        'map',
        default=os.path.join(fishbot_navigation2_dir, 'maps', 'fishbot_map.yaml')
    )
    nav2_param_path = LaunchConfiguration(
        'params_file',
        default=os.path.join(fishbot_navigation2_dir, 'param', 'fishbot_nav2.yaml')
    )

    return LaunchDescription([
        # 引入 nav2_bringup 官方标准启动文件
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
            ),
            launch_arguments={
                'map': map_yaml_path,
                'use_sim_time': use_sim_time,
                'params_file': nav2_param_path
            }.items(),
        ),
        # 启动带 Nav2 面板的 RViz2（强制走 X11 兼容模式防卡死）
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_dir],
            parameters=[{'use_sim_time': use_sim_time}],
            additional_env={
                 'QT_QPA_PLATFORM': 'xcb',
                 'LIBGL_ALWAYS_SOFTWARE': '1',
            },
            output='screen'
        ),
    ])
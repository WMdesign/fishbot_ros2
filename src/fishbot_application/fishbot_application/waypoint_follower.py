#!/usr/bin/env python3
import math
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def create_pose(navigator: BasicNavigator, x: float, y: float, yaw: float = 0.0) -> PoseStamped:
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def main():
    rclpy.init()
    navigator = BasicNavigator()
    navigator.waitUntilNav2Active()

    # 构造航点列表：(x, y, yaw弧度)，默认坐标位于当前地图左侧空旷走廊
    waypoints_coords = [
        (1.5, 0.0, 0.0),
        (2.5, 0.0, math.pi),   # 到达后掉头 180°
        (0.0, 0.0, 0.0),       # 返回起点并恢复初始朝向
    ]
    goal_poses = [create_pose(navigator, x, y, yaw) for x, y, yaw in waypoints_coords]

    # 逐点停靠巡航（若想平滑通过不停车，将 followWaypoints 改为 goThroughPoses）
    navigator.followWaypoints(goal_poses)

    i = 0
    while not navigator.isTaskComplete():
        i += 1
        feedback = navigator.getFeedback()
        if feedback and i % 10 == 0:
            print(f'正在前往第 {feedback.current_waypoint + 1}/{len(goal_poses)} 个航点...')

    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        print('全部航点巡航完成！')
    elif result == TaskResult.CANCELED:
        print('巡航任务被取消！')
    elif result == TaskResult.FAILED:
        print('巡航任务失败！')

    rclpy.shutdown()


if __name__ == '__main__':
    main()
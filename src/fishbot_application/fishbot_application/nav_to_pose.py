#!/usr/bin/env python3
import math
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def create_pose(navigator: BasicNavigator, x: float, y: float, yaw: float = 0.0) -> PoseStamped:
    """根据 (x, y, yaw弧度) 构造 map 坐标系下的目标位姿"""
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def send_goal(navigator: BasicNavigator, x: float, y: float, yaw: float, label: str):
    """发送单个目标点并监控剩余距离与超时"""
    goal_pose = create_pose(navigator, x, y, yaw)
    navigator.goToPose(goal_pose)

    i = 0
    while not navigator.isTaskComplete():
        i += 1
        feedback = navigator.getFeedback()
        if feedback:
            if i % 10 == 0:
                print(
                    f'[{label}] 剩余距离: {feedback.distance_remaining:.2f} m | '
                    f'已耗时: {feedback.navigation_time.sec} s'
                )
            if feedback.navigation_time.sec > 600:
                print(f'[{label}] 超过 600s，取消任务')
                navigator.cancelTask()

    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        print(f'[{label}] 导航成功！')
    elif result == TaskResult.CANCELED:
        print(f'[{label}] 导航被取消！')
    elif result == TaskResult.FAILED:
        print(f'[{label}] 导航失败！')


def main():
    rclpy.init()
    navigator = BasicNavigator()

    # 若启动 Nav2 时未自动定位，取消下面两行注释手动设置原点
    # initial_pose = create_pose(navigator, 0.0, 0.0, 0.0)
    # navigator.setInitialPose(initial_pose)

    # 等待 AMCL 与 Nav2 节点全部处于 active 状态
    navigator.waitUntilNav2Active()

    # 依次导航：先前往前方 (1.5, 0.0)，再返回原点 (0.0, 0.0)
    send_goal(navigator, 1.5, 0.0, 0.0, '目标点1')
    send_goal(navigator, 0.0, 0.0, 0.0, '返回起点')

    rclpy.shutdown()


if __name__ == '__main__':
    main()
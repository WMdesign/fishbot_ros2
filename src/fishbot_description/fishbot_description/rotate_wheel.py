#!/usr/bin/env python3
import threading
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from rcl_interfaces.msg import ParameterDescriptor, FloatingPointRange


class RotateWheelNode(Node):
    def __init__(self, name):
        super().__init__(name)
        self.get_logger().info(f"node {name} init..")
        # 1. 创建 /joint_states 话题发布者
        self.joint_states_publisher_ = self.create_publisher(JointState, "joint_states", 10)
        # 2. 初始化关节状态变量
        self._init_joint_states()
        # 3. 声明左右轮速度参数（配置范围描述符，使 rqt 自动生成滑动条）
        speed_descriptor = ParameterDescriptor(
            description="Wheel angular velocity (rad/s)",
            floating_point_range=[
                FloatingPointRange(from_value=-30.0, to_value=30.0, step=0.1)
            ]
        )
        self.declare_parameter("left_wheel_speed", 0.0, speed_descriptor)
        self.declare_parameter("right_wheel_speed", 0.0, speed_descriptor)

        # 4. 设置发布频率为 30Hz，并启动后台发布线程
        self.pub_rate = 30
        self.thread_ = threading.Thread(target=self._thread_pub)
        self.thread_.start()

    def _init_joint_states(self):
        self.joint_speeds = [0.0, 0.0]
        self.joint_states = JointState()
        self.joint_states.header.stamp = self.get_clock().now().to_msg()
        self.joint_states.header.frame_id = ""
        self.joint_states.name = ['left_wheel_joint', 'right_wheel_joint']
        self.joint_states.position = [0.0, 0.0]
        self.joint_states.velocity = self.joint_speeds
        self.joint_states.effort = []

    def _thread_pub(self):
        last_update_time = time.time()
        while rclpy.ok():
            delta_time = time.time() - last_update_time
            last_update_time = time.time()
            # 实时读取最新的左右轮速度参数
            left_speed = self.get_parameter("left_wheel_speed").value
            right_speed = self.get_parameter("right_wheel_speed").value
            self.joint_speeds = [left_speed, right_speed]

            # 根据时间差和角速度累加计算新的旋转角度
            self.joint_states.position[0] += delta_time * self.joint_speeds[0]
            self.joint_states.position[1] += delta_time * self.joint_speeds[1]
            self.joint_states.velocity = self.joint_speeds
            # 更新时间戳并发布消息
            self.joint_states.header.stamp = self.get_clock().now().to_msg()
            self.joint_states_publisher_.publish(self.joint_states)
            self.create_rate(self.pub_rate).sleep()


def main(args=None):
    rclpy.init(args=args)
    node = RotateWheelNode("rotate_wheel")
    rclpy.spin(node)
    rclpy.shutdown()
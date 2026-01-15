#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS 2夹爪控制节点
功能：提供服务/话题接口控制夹爪闭合/张开
适配引脚：PIN16(D23)=DIR，PIN18(D24)=PUL
"""

import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger  # ROS 2标准触发服务（无参数，返回成功/失败）
import RPi.GPIO as GPIO
import time

# ===================== 全局配置 =====================
# 引脚定义（BCM编号）
DIR_PIN = 23   # 物理PIN16 → 方向引脚
PUL_PIN = 24   # 物理PIN18 → 脉冲引脚
# 电机参数
STEP_DELAY = 0.0001    # 脉冲间隔（越小转速越快）
CLOSE_STEPS = 8200     # 夹爪闭合所需脉冲数
OPEN_STEPS = 8200      # 夹爪张开所需脉冲数

class GripperControlNode(Node):
    """ROS 2夹爪控制节点类"""
    def __init__(self):
        # 初始化节点，命名为"gripper_control_node"
        super().__init__("gripper_control_node")
        
        # 1. 初始化GPIO
        self._init_gpio()
        
        # 2. 创建ROS 2服务（提供控制接口）
        # 闭合夹爪服务：/gripper/close
        self.close_service = self.create_service(
            Trigger,
            "/gripper/close",
            self.close_gripper_callback
        )
        # 张开夹爪服务：/gripper/open
        self.open_service = self.create_service(
            Trigger,
            "/gripper/open",
            self.open_gripper_callback
        )
        
        self.get_logger().info("夹爪控制节点已启动！")
        self.get_logger().info("服务列表：")
        self.get_logger().info("  - /gripper/close：闭合夹爪")
        self.get_logger().info("  - /gripper/open：张开夹爪")

    def _init_gpio(self):
        """初始化GPIO（内部私有函数）"""
        try:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(DIR_PIN, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(PUL_PIN, GPIO.OUT, initial=GPIO.LOW)
            self.get_logger().debug("GPIO初始化完成")
        except Exception as e:
            self.get_logger().error(f"GPIO初始化失败：{e}")
            raise

    def _send_pulses(self, direction, total_steps, step_delay=STEP_DELAY):
        """
        发送脉冲控制电机转动（内部私有函数）
        :param direction: GPIO.HIGH/GPIO.LOW → 转动方向
        :param total_steps: 总脉冲数
        :param step_delay: 脉冲间隔
        """
        try:
            # 设置方向
            GPIO.output(DIR_PIN, direction)
            self.get_logger().info(f"开始发送脉冲，总步数：{total_steps}")
            
            # 发送脉冲
            for step in range(total_steps):
                GPIO.output(PUL_PIN, GPIO.HIGH)
                time.sleep(step_delay)
                GPIO.output(PUL_PIN, GPIO.LOW)
                time.sleep(step_delay)
                
                # 每500步打印进度（ROS日志）
                if (step + 1) % 500 == 0:
                    self.get_logger().debug(f"进度：{step + 1}/{total_steps} 步")
            
            return True
        except Exception as e:
            self.get_logger().error(f"发送脉冲失败：{e}")
            return False

    def close_gripper_callback(self, request, response):
        """闭合夹爪服务回调函数"""
        self.get_logger().info("收到夹爪闭合请求")
        # 发送闭合脉冲（方向HIGH）
        success = self._send_pulses(GPIO.HIGH, CLOSE_STEPS)
        
        # 设置服务返回结果
        response.success = success
        if success:
            response.message = "夹爪闭合成功！"
            self.get_logger().info("夹爪闭合完成")
        else:
            response.message = "夹爪闭合失败！"
            self.get_logger().error("夹爪闭合失败")
        return response

    def open_gripper_callback(self, request, response):
        """张开夹爪服务回调函数"""
        self.get_logger().info("收到夹爪张开请求")
        # 发送张开脉冲（方向LOW）
        success = self._send_pulses(GPIO.LOW, OPEN_STEPS)
        
        # 设置服务返回结果
        response.success = success
        if success:
            response.message = "夹爪张开成功！"
            self.get_logger().info("夹爪张开完成")
        else:
            response.message = "夹爪张开失败！"
            self.get_logger().error("夹爪张开失败")
        return response

    def destroy_node(self):
        """节点销毁时清理GPIO"""
        GPIO.cleanup()
        self.get_logger().info("GPIO资源已清理")
        super().destroy_node()

def main(args=None):
    # 初始化ROS 2
    rclpy.init(args=args)
    
    # 创建节点实例
    gripper_node = GripperControlNode()
    
    # 自旋节点（保持运行）
    try:
        rclpy.spin(gripper_node)
    except KeyboardInterrupt:
        gripper_node.get_logger().info("⚠️ 节点被用户中断")
    finally:
        # 销毁节点
        gripper_node.destroy_node()
        # 关闭ROS 2
        rclpy.shutdown()

if __name__ == '__main__':
    main()

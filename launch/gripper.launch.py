from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # 定义夹爪控制节点
    gripper_node = Node(
        package='gripper_control',
        executable='gripper_control_node',
        name='gripper_control_node',
        output='screen',  # 日志输出到终端
        emulate_tty=True  # 支持彩色日志
    )
    
    # 返回启动描述
    return LaunchDescription([
        gripper_node
    ])

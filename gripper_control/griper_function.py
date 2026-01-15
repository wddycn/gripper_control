#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
夹爪控制模块：封装步进电机驱动夹爪闭合/张开的函数
适配引脚：PIN16(D23)=DIR，PIN18(D24)=PUL
"""

import RPi.GPIO as GPIO
import time

# ===================== 全局配置（可根据需求调整） =====================
# 引脚定义（BCM编号）
DIR_PIN = 23   # 物理PIN16 → 方向引脚
PUL_PIN = 24   # 物理PIN18 → 脉冲引脚
# 电机参数
STEP_DELAY = 0.0001    # 脉冲间隔（越小转速越快）
CLOSE_STEPS = 8200     # 夹爪闭合所需脉冲数
OPEN_STEPS = 8200      # 夹爪张开所需脉冲数（默认和闭合相同，可按需调整）

def init_gpio():
    """
    初始化GPIO引脚（调用夹爪控制函数前需先执行）
    """
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(DIR_PIN, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(PUL_PIN, GPIO.OUT, initial=GPIO.LOW)
        print("✅ GPIO初始化完成")
    except Exception as e:
        print(f"❌ GPIO初始化失败：{e}")
        raise

def close_gripper(step_delay=STEP_DELAY, total_steps=CLOSE_STEPS):
    """
    控制夹爪闭合
    :param step_delay: 脉冲间隔（可选，默认使用全局配置）
    :param total_steps: 闭合所需脉冲数（可选，默认使用全局配置）
    :return: bool - 执行成功返回True，失败返回False
    """
    try:
        # 确认GPIO已初始化（防止未调用init_gpio的情况）
        if not GPIO.getmode():
            init_gpio()
        
        # 设置夹爪闭合方向（根据你的实际测试结果，这里保持HIGH）
        GPIO.output(DIR_PIN, GPIO.HIGH)
        print(f"📌 开始闭合夹爪，总脉冲数：{total_steps}")
        
        # 发送脉冲
        for step in range(total_steps):
            GPIO.output(PUL_PIN, GPIO.HIGH)
            time.sleep(step_delay)
            GPIO.output(PUL_PIN, GPIO.LOW)
            time.sleep(step_delay)
            
            # 每500步打印进度（减少日志刷屏）
            if (step + 1) % 500 == 0:
                print(f"闭合进度：{step + 1}/{total_steps} 步")
        
        print("✅ 夹爪闭合完成！")
        return True
    
    except Exception as e:
        print(f"❌ 夹爪闭合失败：{e}")
        return False

def open_gripper(step_delay=STEP_DELAY, total_steps=OPEN_STEPS):
    """
    控制夹爪张开（反向转动）
    :param step_delay: 脉冲间隔（可选）
    :param total_steps: 张开所需脉冲数（可选）
    :return: bool - 执行成功返回True，失败返回False
    """
    try:
        # 确认GPIO已初始化
        if not GPIO.getmode():
            init_gpio()
        
        # 设置夹爪张开方向（和闭合相反，设为LOW）
        GPIO.output(DIR_PIN, GPIO.LOW)
        print(f"📌 开始张开夹爪，总脉冲数：{total_steps}")
        
        # 发送脉冲
        for step in range(total_steps):
            GPIO.output(PUL_PIN, GPIO.HIGH)
            time.sleep(step_delay)
            GPIO.output(PUL_PIN, GPIO.LOW)
            time.sleep(step_delay)
            
            if (step + 1) % 500 == 0:
                print(f"张开进度：{step + 1}/{total_steps} 步")
        
        print("✅ 夹爪张开完成！")
        return True
    
    except Exception as e:
        print(f"❌ 夹爪张开失败：{e}")
        return False

def cleanup_gpio():
    """
    清理GPIO资源（程序结束时调用）
    """
    try:
        GPIO.cleanup()
        print("🔌 GPIO资源已清理")
    except Exception as e:
        print(f"❌ GPIO清理失败：{e}")

# ===================== 测试代码（直接运行该文件时执行） =====================
if __name__ == '__main__':
    try:
        # 初始化GPIO
        init_gpio()
        # # 测试闭合夹爪
        close_gripper()
        # # 延时2秒后张开（可选）
        # time.sleep(2)
        # open_gripper()
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
    finally:
        cleanup_gpio()

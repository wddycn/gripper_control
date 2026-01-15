# 夹爪使用教程
## 接线
### 硬件要求：
1.jetson orin nano

2.tb6600驱动器

3.42步进电机
### 接线说明
1.步进电机引出来四根信号线，然后按照以下方式接线

![alt text](image-1.png)

2.PUL+ 接在 D24（jetson）

3.DIR+ 接在 D23（jetson）

4.ENA- 接在 GND（jetson）

5.电源接24V

6.tb6600驱动器选择1600脉冲/1.5A

![alt text](image.png)

## 启动实例

1.由于我使用的是D23和D24引脚，因此在每次开机之后都要将引脚配置成普通GPIO模式，不然就一直是复用模式，终端输入：
```bash
sudo busybox devmem 0x243D020 w 0x5  #D23
sudo busybox devmem 0x243D010 w 0x5  #D24
```
2.然后编译此功能包
```bash
colcon build

source install/setup.bash
```

3.两种启动方式
```bash
ros2 run gripper_control gripper_control_node  #通过节点启动
#或
ros2 launch gripper_control gripper_launch.py  #通过laucnh文件启动
```

4.另开一个终端进行控制
```bash
ros2 service call /gripper/close std_srvs/srv/Trigger {}  #闭合夹爪

ros2 service call /gripper/open std_srvs/srv/Trigger {}  #张开夹爪 
```
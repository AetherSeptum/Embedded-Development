# AI机器视觉智控系统

> 来源：腾讯文档 <https://docs.qq.com/doc/DSkJFZ0VUd3FSY1FY>
>
> 本文档由该在线文档整理为 Markdown，原文档中的截图已一并保存到 `images/` 目录。

## 整体流程

![整体流程](images/img-001.png)

## Qt环境搭建

### Qt介绍

![Qt介绍](images/img-002.png)

### 安装Qt Creator

本次使用的开发环境为Qt Creator 5.4，位置如下

![Qt Creator 安装包位置](images/img-003.png)

双击安装包，进入安装程序

出现弹窗我们选择接收并且点击下一步。

![安装向导](images/img-004.png)

整个安装过程几乎一直下一步，只需要避免使用任何包含中文的路径！！！

推荐安装路径

```
D:\Qt\Qt5.4.0
```

![推荐安装路径](images/img-005.png)

选择所有组件

![选择所有组件](images/img-006.png)

同意许可协议

![同意许可协议](images/img-007.png)

默认下一步，最后安装

![默认下一步，最后安装](images/img-008.png)

默认选项安装完成后自动启动Qt Creator程序，如果手动启动需要在Win中搜索Qt后启动。

![启动程序路径](images/img-009.png)

启动程序路径

![启动程序](images/img-010.png)

#### 验证Qt环境是否可以使用

创建一个简单的Qt项目尝试调用OpenCV功能，操作步骤如下：

启动Qt Creator后，点击 ![新建项目按钮](images/img-011.png) 按钮，可以开始新建项目。

按序创建Qt控制台应用

![创建Qt控制台应用](images/img-012.png)

自定义项目名称和路径，不要包含任何中文！！！！![自定义项目名称和路径](images/img-013.png)

直接点击下一步

![直接点击下一步](images/img-014.png)

点击完成

![点击完成](images/img-015.png)

生成项目

![生成项目](images/img-016.png)

运行项目

![运行项目](images/img-017.png)

出现黑色终端，说明qt安装成功，没有任何问题

![运行效果](images/img-018.png)

### OpenCV介绍

![OpenCV介绍](images/img-019.png)

OpenCV（Open Source Computer Vision Library）是一个开源的计算机视觉库，它提供了丰富的图像处理和计算机视觉处理功能。该库由英特尔公司发起，并在BSD许可证下发布，这意味着：

- ✅ 免费使用
- ✅ 开放源代码
- ✅ 商业应用友好

技术特点：

- 内部使用C++实现，性能高效
- 提供Python、C++等多种语言接口
- 跨平台支持（Windows、Linux、macOS）

| 人机互动 | 物体识别 | 图像分割 |
| :---: | :---: | :---: |
| ![人机互动](images/img-020.png) | ![物体识别](images/img-021.png) | ![图像分割](images/img-022.png) |

| 人脸识别 | 自动驾驶 |
| :---: | :---: |
| ![人脸识别](images/img-023.png) | ![自动驾驶](images/img-024.png) |

### 安装OpenCV库

OpenCV支持不同的开发语言与开发环境，本次搭建的开发环境，基于Qt5.4。

环境配置步骤如下：

找到资料包里的opencv

![找到资料包里的opencv](images/img-025.png)

把以下文件夹剪切到D盘

![剪切文件夹到D盘](images/img-026.png)

在D盘粘贴后，打开opencv文件夹，显示内容如下图所示

![opencv文件夹内容](images/img-027.png)

强调：文件路径与我必须一致

#### 添加OpenCV环境变量

给电脑添加OpenCV环境变量的Path

从控制面板找到环境变量

![从控制面板找到环境变量](images/img-028.png)

打开系统属性的环境变量（以管理员权限打开）

![打开系统属性的环境变量](images/img-029.png)

![系统属性](images/img-030.png)

OpenCV的环境变量的Path如下

逐级点击确定

![逐级点击确定](images/img-031.png)

重启电脑

#### 验证OpenCV是否可以使用

1.添加OpenCV库路径

![添加OpenCV库路径](images/img-032.png)

![添加OpenCV库路径](images/img-033.png)

### 摄像头捕捉实验

核心代码

![核心代码](images/img-034.png)

实现效果

![实现效果](images/img-035.png)

### 计算机如何存储图像

计算机眼中的图像：[https://www.bilibili.com/video/BV1Q94y1B7Ze/](https://www.bilibili.com/video/BV1Q94y1B7Ze/)

图像的基本单元为像素，每个像素存储着图像的颜色，亮度和透明度，一张图片由很多的像素组成的。

![像素](images/img-036.png)

一个像素格中有三个通道，即RGB   R:红色（0-255）  G：绿色（0-255）  B：蓝色（0-255）

单独一个像素点放大我们从侧面观察，实际上是有是三个通道的，即RGB，所以图像本质是三维数组（高度×宽度×通道））

![三通道](images/img-037.png)

#### 灰度处理

原图：                               灰度图：

| 原图 | 灰度图 |
| :---: | :---: |
| ![原图](images/img-038.png) | ![灰度图](images/img-039.png) |

#### Haar级联分类器

![Haar级联分类器](images/img-040.png)

核心代码

![核心代码](images/img-041.png)

### 信号槽

#### 概念

信号和槽是两种函数，这是Qt在C++的基础上新增的特性，类似于其他技术中的回调的概念。

可以理解为信号槽机制就是：“如果A发起了信号......，则B对象去执行动作...... ”

信号槽通过程序员提前设定好的约定，可以实现对象之间的通信，

#### 函数原型

按钮按下，窗口关闭

#### 信号槽移动实验

1.新建窗口项目

![新建窗口项目](images/img-042.png)

2.新建项目

![新建项目](images/img-043.png)

一直下一步

选择QDialog类

![选择QDialog类](images/img-044.png)

项目架构

加黑加粗的项目名称表明是活动项目，可以直接运行。

![项目架构](images/img-045.png)

拖拽按钮

![拖拽按钮](images/img-046.png)

代码编写

![代码编写](images/img-047.png)

### 定时器版本人脸识别

![定时器版本人脸识别](images/img-048.png)

## 硬件介绍

### 开发板

![开发板](images/img-049.png)

### STLink

STLink是用于将程序下载到单片机存储器中的设备

![STLink](images/img-050.png)

### 串口线

用于串口通信

![串口线](images/img-051.png)

![串口线](images/img-052.png)

![串口线](images/img-053.png)

## 开发环境介绍

### 简单介绍

![CubeIDE](images/img-054.png)

CubeIDE是STMicroelectronics推出的一款专为STM32微控制器系列设计的集成开发环境（IDE），基于Eclipse平台，提供了强大的代码编辑、调试和项目管理功能。

官方主推集成度更高的一款IDE，完全免费。

只能针对ST芯片进行开发。

由于不能支持其它芯片，再加上Keil的历史太久远（1980年），市占很高，难以取代Keil。

基于Eclipse，界面和使用更偏现代化软件，也更好扩展。

cubeMX是ST的，CubeIDE是ST的，Keil不是。

### 安装环境常见问题

#### 问题1：有中文路径的问题

错误截图

![错误截图](images/img-055.png)

解决：

查看软件包放的位置是否为中文路径，若是，将软件包移动到其他非中文路径进行安装。

查看用户名是否为中文路径，若是，需要修改环境变量到TEMP和TMP，再进行安装。

![解决方式](images/img-056.png)

#### 问题2：用户名是中文

![问题2](images/img-057.png)

修改环境变量的TEMP和TMP可以解决。

打开控制面板

![打开控制面板](images/img-058.png)

搜索环境

![搜索环境](images/img-059.png)

点击编辑系统环境变量

![点击编辑系统环境变量](images/img-060.png)

在弹窗中点击环境变量

![在弹窗中点击环境变量](images/img-061.png)

观察路径是否有中文

![观察路径是否有中文](images/img-062.png)

如果存在中文的话，在D盘新建两个文件夹，TEMP，TMP

![新建TEMP、TMP文件夹](images/img-063.png)

文件夹建好后，选中环境变量，浏览目录，将 TEMP 修改到 D 盘的 TEMP，TMP 同 TEMP 一样，修改之后即可解决。

![修改环境变量](images/img-064.png)

### 导入依赖包

打开软件。右击管理员身份打开

![以管理员身份打开](images/img-065.png)

打开cubeIDE（如果有工作区弹窗跳出，填写如图）

路径填写没有中文的文件夹：

![填写工作区路径](images/img-066.png)

打开CUBEIDE，点击help

![点击help](images/img-067.png)

注意 弹窗可能出现在桌面最后，需要最小化当前所有的窗口才能看见

从本地导入依赖包

![从本地导入依赖包](images/img-068.png)

接受条款，点击finished

检查一下是否导入成功

![检查是否导入成功](images/img-069.png)

### [IDE优化](https://docs.qq.com/doc/DSmdzdGtWY0p0Qm16)

### 环境的检测

新建一个工程

![新建一个工程](images/img-070.png)

等待创建工程

![等待创建工程](images/img-071.png)

![等待创建工程](images/img-072.png)

选择要开发的单片机的型号

STM32G030C8T6

![选择单片机型号](images/img-073.png)

给项目起一个名字

![给项目起名字](images/img-074.png)

选择相应版本的依赖包，点击finished

![选择依赖包](images/img-075.png)

![选择依赖包](images/img-076.png)

进入到芯片的配置界面

![芯片配置界面](images/img-077.png)

勾选烧录引脚

作用是让代码烧录到单片机当中。

![勾选烧录引脚](images/img-078.png)

![勾选烧录引脚](images/img-079.png)

配置时钟频率为64MHZ

![配置时钟频率为64MHZ](images/img-080.png)

面试题：本次项目时钟的时钟频率是多少？时钟频率有什么作用？时钟频率有什么限制吗？

勾选分文件编程

![勾选分文件编程](images/img-081.png)

点击ctrl + s保存工程（注意：每次再修改完之后都需要重新保存）

点击ctrl + s之后一直点击yes即可

![保存工程](images/img-082.png)

编译工程，提示如下空工程创建成功。

![编译工程](images/img-083.png)

## GPIO 基础

### 什么是GPIO

![什么是GPIO](images/img-084.png)

### 应用

input： 输入-----采集信息 各种传感器能采集到的，按键，声音。

output： 输出-----控制外部设备 LED灯，数码管，继电器。

## 点灯实验

观察实物，找到要点亮的LED灯，看白色的丝印

![观察实物](images/img-085.png)

通过底板原理图，找到D7

![底板原理图](images/img-086.png)

以led2为例

找芯片对应的引脚

![找芯片对应的引脚](images/img-087.png)

打开核心板原理图

![核心板原理图](images/img-088.png)

配置外设引脚

![配置外设引脚](images/img-089.png)

编译代码

![编译代码](images/img-090.png)

![编译代码](images/img-091.png)

![编译代码](images/img-092.png)

实现效果

![实现效果](images/img-093.png)

出现如下问题：

![出现问题](images/img-094.png)

解决方法：下载解压

![解决方法](images/img-095.png)

![解决方法](images/img-096.png)

升级成功后再次点击运行按钮，即可完成下载，此时可以看现象了（后续不会再要求升级了）。

下载时候如果弹出这个提示框，直接点击ok即可。

![提示框](images/img-097.png)

### 控制黄灯闪烁实验

查看函数原型

![查看函数原型](images/img-098.png)

实现代码

![实现代码](images/img-099.png)

## 通信

有线通信：串口通信，spi，iic，RS232,RS485

无线通信：wifi，蓝牙，zigbee，lora

### 有线通信

#### 根据数据传输位数

串行通信

使用一条数据线，将数据一位一位地依次传输，每一位数据占据一个固定的时间长度。经常用于计算机与计算机,或者计算机与外设,比如说数据传输线, 比如数据线

![串行通信](images/img-100.png)

并行通信

并行通信是指多比特数据同时通过并行线进行传送，这样数据传送速度大大提高,比如说我们的打印机,例如打印一张图片时需要传输大量数据，如果使用串行通信，传输速度会非常慢，还比如计算机内部：计算机内部的各个部件之间也需要进行并行通信，例如CPU和内存之间的数据传输。

![并行通信](images/img-101.png)

#### 有无时钟线

同步通信

通信双方使用的是同一个时钟源，通过同一时钟发送不要校准。

异步通信

通信双方有自己的时钟源，当用不同的时钟频率发送数据、数据乱序。双方需要规定同一传输熟虑收发消息。通过规定传输速率保证数据传输一致。

波特率：9600 bit/s  115200 bit/s

#### 通信方向划分

- 单工通信：只能一方发送，另一方接收。如：收音机
- 半双工通信：同一时间，一方发送、一方接收。 如：对讲机
- 全双工通信：同一时间，双发均可以发送和接收消息。如：手机

#### 常见有线通信方式

1》串口通信

全双工串行异步

![串口通信](images/img-102.png)

3. 数据帧格式

在串口通信中，除了数据位之外，还可以定义停止位和校验位。数据位指的是要传输的实际数据位数，常见的取值有5、6、7和8位。停止位用于指示每个数据字节的结束，常见的取值是1位或2位。校验位用于在数据传输中检测和纠正错误，常见的校验方式有奇偶校验、偶校验和无校验。

![数据帧格式](images/img-103.png)

### 串口通信实验

使用单片机发送数据给电脑

寻找引脚

观察开发板，串口丝印

![观察开发板，串口丝印](images/img-104.png)

寻找底板与核心板，找对应引脚

![寻找底板与核心板，找对应引脚](images/img-105.png)

IDE配置

![IDE配置](images/img-106.png)

单片机给电脑发送数据

![单片机给电脑发送数据](images/img-107.png)

使用出串口调试助手接收数据

![使用串口调试助手接收数据](images/img-108.png)

### 串口接收数据实验

中断：打断自己正在做的事情，去干另一件事情，干完了之后又回到原来的事情继续

串口：正在执行程序，接收到串口数据后，去执行串口中断服务函数

![串口接收数据实验](images/img-109.png)

配置外设

![配置外设](images/img-110.png)

代码编写

打开串口接收中断

![打开串口接收中断](images/img-111.png)

定义串口回调函数

![定义串口回调函数](images/img-112.png)

![定义串口回调函数](images/img-113.png)

### 练习：设计单独控制一个led灯的控制

## 门锁控制实验

### 7.1实验器材

![实验器材](images/img-114.png)

### 硬件连线

| 开发板 | 扩展板 | 门锁 |
| --- | --- | --- |
| GND | GND |  |
| 5V | VCC |  |
|  | GND | 黑线 |
|  | GND | 黄线 |
| D2(PB8) |  | 蓝线（读取门锁状态。1 开锁状态，0 关锁状态） |
|  | 继电器的1 | 红线（控制透明按键 0按键不变，1按键按下） |
| D1（PB7） | J1 |  |

### 门锁状态获取实验

根据原理图可知D2对应单片机中的PB8

把PB8引脚设置为输入

![把PB8引脚设置为输入](images/img-115.png)

配置引脚模式为上拉输入

![配置引脚模式为上拉输入](images/img-116.png)

代码实现

开启串口重定向

![开启串口重定向](images/img-117.png)

循环输出获取到的门锁状态

![循环输出获取到的门锁状态](images/img-118.png)

实现效果

![实现效果](images/img-119.png)

### 门锁控制实验

环境配置

![环境配置](images/img-120.png)

代码实现

![代码实现](images/img-121.png)

添加控制命令

![添加控制命令](images/img-122.png)

### 综合联调

#### 硬件端代码

![硬件端代码](images/img-123.png)

上位机和硬件驱动端通信协议规定

核心代码

硬件端添加通信协议

![硬件端添加通信协议](images/img-124.png)

添加上报门锁状态

![添加上报门锁状态](images/img-125.png)

屏蔽回调函数中的回复

![屏蔽回调函数中的回复](images/img-126.png)

成功效果如图

![成功效果](images/img-127.png)

#### 软件端代码

追加串口通信模块：serialport

![追加串口通信模块：serialport](images/img-128.png)

导入串口的操作头文件，先定义一个全局变量的串口才能使用

![导入串口头文件并定义全局串口](images/img-129.png)

在主函数中初始化(设置串口属性)并打开串口

![在主函数中初始化并打开串口](images/img-130.png)

![在主函数中初始化并打开串口](images/img-131.png)

读写串口数据

![读写串口数据](images/img-132.png)

定义槽函数

![定义槽函数](images/img-133.png)

软件端完整代码

![软件端完整代码](images/img-134.png)

## PPT制作要求

以小组为单位上交材料，每个小组只交一份

上交资料：

- PPT
- 录制视频
- 代码压缩包

## 附录：补充笔记与代码

> 以下内容在原文档中以文本框/代码块形式出现，按出现顺序整理在此。

### OpenCV 环境变量 Path

```
D:\opencv\opencv3.4-install\install\x86\mingw\bin
```

### OpenCV 工程配置（.pro）

```
INCLUDEPATH += D:/opencv/opencv3.4-install/install/include
INCLUDEPATH += D:/opencv/opencv3.4-install/install/include/opencv
INCLUDEPATH += D:/opencv/opencv3.4-install/install/include/opencv2
LIBS += D:/opencv/opencv3.4-install/install/x86/mingw/lib/libopencv_*.a
```

### 图像与像素补充

计算机中以字节为单位，1byte=8bit

日常生活中常见的图像都是RGB三色图，R代表红色、G代表绿色、B代表蓝色。RGB图是由很多个像素点构成的，每一个像素点都是由R、G、B三个颜色混合而成的，几乎所有的颜色都可以通过这三种颜色合成。

而在计算机中，RGB三种颜色被称为RGB三通道，且每个通道的取值都是0~255，根据这三个通道存储的像素值来对应不同的颜色。

openCV使用的是BGR通道显示

在计算机中每个像素点都占用3byte的空间。每个像素点颜色取值1677万多种。

一张图像所占内存空间为：长✖宽×高(3) --- 类似三维数组

### 级联分类器补充

检测人脸是靠OpenCV的级联分类器完成的，级联分类器本身并不仅仅能查找人脸，理论上可以查找任何物体，级联分类器需要一个数据模型，如果数据模型是人脸的，那么它可以查找人脸；如果数据模型是猴子的，那么它可以查找猴子。

数据模型是需要机器学习的，需要至少数千张正样本（我们想识别的物体），还有几倍于正样本的负样本，样本创建是一个比较耗时耗资源的过程，但是前期做好一个优质的样本，对于后期的样本训练以及想获取到一个精度较高的分类器都是密切相关的。

```cpp
CascadeClassifier calssifier("D:/opencv/opencv3.4-install/install/etc/haarcascades/haarcascade_frontalface_alt2.xml");
```

### 信号槽补充

```
connect（按钮,按下,窗口，关闭）
```

- 按键：信号发送的对象
- 按下：发送的信号
- 窗口:接受的对象
- 关闭：接收信号后执行的动作

### 芯片型号补充

本次使用的芯片型号：STM32G030C8T6

ST：ST公司

M：mcu 微型处理器        CPU：中央处理器

    arm架构处理器中的：COrtex-M系列   内核架构

       三个系列： COrtex-A系列    COrtex-R系列    COrtex-M系列

型号不同，硬件集成电路不同，芯片支持包不同。

这次我们使用的硬件开发平台是ST 公司提供CubeIDE平台。集成了CubeMX快速搭建硬件工程和Keil写代码软件到一起进行开发了。提高开发效率。

### GPIO 补充

General-purpose Input Output：通用型输入输出

通用输入输出接口GPIO是嵌入式系统、单片机开发过程中最常用的接口，用户可以通过编程灵活的对接口进行控制，实现对电路板上LED、数码管、按键等常用设备控制驱动，也可以作为串口的数据收发管脚，或AD的接口等复用功能使用。其作用和功能是非常重要的。

```
PB0--->LED4 -->绿灯
PB1-- >LED3 -->蓝灯
PB2-- >LED2 -->黄灯
```

### 串口接收回调函数

```c
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
	
}
```

### 串口重定向

```c
//串口重定向
#include "stdio.h"
int __io_putchar(int ch)
{
	HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, 1000);
	return ch;
}
```

### 项目成果（PPT）要求补充

项目名称：AI机器视觉智控系统

小组成员，每个成员负责的模块

总结知识点，代码进行解析，实现效果的图片

最后需要项目成果视频

实训期间的感悟和收获，过程中遇到的问题或者解决方案

### 上位机通信协议示例

```c
enum CMD_TYPE  //枚举
{
    LOCK_STATE = 0,  //锁状态
    TEMP_VAL,  //温度值
    HUMP_VAL, //湿度值
    CAP_CTL  //抓拍命令
};

struct cmd_t
{
    int type;//要上报什么数据
    int lock_state;
    float temp;
};
```

举例：

如果现在想给上位机上报锁的状态

```c
struct cmd_t cmd;
cmd.type=LOCK_STATE;
cmd.lock_state=锁的状态;
```

如果现在想给上位机上温度数据

```c
struct cmd_t cmd;
cmd.type=TEMP_VAL;
cmd.temp=温度数据;
```

当按键按下给上位机发送一个指令，让上位机保存当前图像帧到指定路径中

```c
struct cmd_t cmd;
cmd.type=CAP_CTL;
```

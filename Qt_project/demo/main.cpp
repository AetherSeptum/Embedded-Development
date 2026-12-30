#include <QCoreApplication>
//引入opencv头文件
#include <opencv2/opencv.hpp>
#include <QTimer>
#include <QSerialPort>
#include <QSerialPortInfo>
using namespace cv;
using namespace std;
//定义串口对象
QSerialPort serial;
//通信协议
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
    float hump;
};

struct cmd_t cmd;
static int state;//存放门锁状态
//1、打开摄像头
    VideoCapture cap(0);//摄像头序号

    CascadeClassifier classifer("E:/opencv/opencv3.4-install/install/etc/haarcascades/haarcascade_frontalface_alt2.xml");//引入工具
    //存放人脸数据
    vector<Rect> faces,faces_hui;
    //定义槽口函数
    void serialSlot()
    {
        int len=serial.read((char*)&cmd,sizeof(cmd));
        switch(cmd.type)
        {
        case LOCK_STATE:
            state=cmd.lock_state;
            if(state==1)
            {
                printf("open\n");
            }
            else if(state==0)
            {
                printf("close\n");
            }
            break;
        case TEMP_VAL:
            printf("recv temp:%.2f\n",cmd.temp);
            break;
        default:
            break;
        }
    }

void globalSlot()
{
    Mat src;//存放图片变量
    Mat gray;
    cap.read(src);
    //转换灰度图片
    //opencv的颜色格式BGR
    cvtColor(src,gray,COLOR_BGR2GRAY);
    classifer.detectMultiScale(gray,faces);
    //标定人脸
    for(int i=0;i<faces.size();i++)
    {
        rectangle(src,faces[i],Scalar(255,0,0),3);
        rectangle(gray,faces[i],Scalar(255,0,0),3);
    }
    if(faces.size()>0)
    {
        if(state==0)
        {
           state=1;
           printf("send open cmd\n");
           serial.write("open",32);
           serial.flush();//清空缓存
        }
    }
    //imshow("gray",gray);
    imshow("image",src);
}

int main(int argc,char *argv[])
{
    QCoreApplication a(argc,argv);




//创建定时器
    QTimer timer;
    timer.start(25);//启动定时器

    QObject::connect(&timer,&QTimer::timeout,globalSlot);
    serial.setPortName("COM6");
    serial.setBaudRate(QSerialPort::Baud115200);
    serial.setDataBits(QSerialPort::Data8);
    serial.setStopBits(QSerialPort::OneStop);
    serial.setParity(QSerialPort::NoParity);
    if(serial.open(QIODevice::ReadWrite)==0)
    {
        printf("open err\n");
        return -1;
    }

    QObject::connect(&serial,&QSerialPort::readyRead,serialSlot);
//2、显示图片
//    while知道条件
//   for知道次数


    return a.exec();
}

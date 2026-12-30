#include <QCoreApplication>
#include <opencv2/opencv.hpp>
#include <QTimer>
#include <QSerialPort>
#include <QSerialPortInfo>
#include <QDebug>
#include <QFile>

using namespace cv;
using namespace std;

QSerialPort serial;

// 通信协议
enum CMD_TYPE {
    LOCK_STATE = 0,
    TEMP_VAL,
    HUMP_VAL,
    CAP_CTL
};

struct cmd_t {
    int type;
    int lock_state;
    float temp;
    float hump;
};
struct cmd_t cmd;
static int state = 0;

// 摄像头 / 人脸检测
VideoCapture cap(0);
CascadeClassifier classifier("E:/opencv/opencv3.4-install/install/etc/haarcascades/haarcascade_frontalface_alt2.xml");
vector<Rect> faces;

// ===== 人脸模板（录入后保存在内存 + 磁盘） =====
Mat g_faceTemplate;           // 录入人脸的归一化灰度图
bool g_hasTemplate = false;
const char* FACE_MODEL_FILE = "face_model.yml";

// 把检测到的人脸区域裁剪并归一化成 100x100 灰度图
Mat extractFace(const Mat& gray, const Rect& r)
{
    Mat face = gray(r).clone();
    resize(face, face, Size(100, 100));
    // 直方图均衡化，增强光照鲁棒性
    equalizeHist(face, face);
    return face;
}

// 比较两张人脸：用归一化相关系数（0~1，越大越像）
double compareFace(const Mat& a, const Mat& b)
{
    Mat ma, mb;
    a.convertTo(ma, CV_32F);
    b.convertTo(mb, CV_32F);
    // 归一化到 0 均值、单位方差
    Mat ga, gb;
    Mat ma2 = ma - mean(ma)[0];
    Mat mb2 = mb - mean(mb)[0];
    double normA = norm(ma2, NORM_L2);
    double normB = norm(mb2, NORM_L2);
    if (normA < 1e-6 || normB < 1e-6) return 0;
    double dot = ma2.dot(mb2);
    return dot / (normA * normB); // 余弦相似度，范围 -1~1
}

// 保存 / 加载模板
void saveTemplate()
{
    if (!g_hasTemplate) return;
    FileStorage fs(FACE_MODEL_FILE, FileStorage::WRITE);
    if (fs.isOpened()) {
        fs << "face" << g_faceTemplate;
        fs.release();
        printf("face template saved\n");
    }
}

bool loadTemplate()
{
    FileStorage fs(FACE_MODEL_FILE, FileStorage::READ);
    if (!fs.isOpened()) return false;
    fs["face"] >> g_faceTemplate;
    fs.release();
    if (g_faceTemplate.empty()) return false;
    g_hasTemplate = true;
    printf("face template loaded\n");
    return true;
}

// 录入模式：在 globalSlot 里由键盘触发（或单独函数）
// 按 'e' 录入当前最大人脸
void enrollCurrentFace(const Mat& gray)
{
    faces.clear();
    classifier.detectMultiScale(gray, faces);
    if (faces.empty()) {
        printf("no face to enroll\n");
        return;
    }
    // 取最大人脸
    int best = 0;
    for (int i = 1; i < (int)faces.size(); i++)
        if (faces[i].area() > faces[best].area()) best = i;

    g_faceTemplate = extractFace(gray, faces[best]);
    g_hasTemplate = true;
    saveTemplate();
    printf("enroll success\n");
}

// 串口接收槽
void serialSlot()
{
    if (serial.bytesAvailable() < (qint64)sizeof(cmd)) return;
    serial.read((char*)&cmd, sizeof(cmd));
    switch (cmd.type) {
    case LOCK_STATE:
        state = cmd.lock_state;
        if (state == 1) printf("open\n");
        else if (state == 0) printf("close\n");
        break;
    case TEMP_VAL:
        printf("recv temp:%.2f\n", cmd.temp);
        break;
    default:
        break;
    }
}

void globalSlot()
{
    Mat src, gray;
    cap.read(src);
    if (src.empty()) return;
    cvtColor(src, gray, COLOR_BGR2GRAY);

    faces.clear();
    classifier.detectMultiScale(gray, faces);
    for (int i = 0; i < (int)faces.size(); i++) {
        rectangle(src, faces[i], Scalar(255, 0, 0), 3);
        rectangle(gray, faces[i], Scalar(255, 0, 0), 3);
    }

    // 如果已录入模板且检测到人脸，做识别
    if (g_hasTemplate && !faces.empty()) {
        int best = 0;
        for (int i = 1; i < (int)faces.size(); i++)
            if (faces[i].area() > faces[best].area()) best = i;

        Mat cur = extractFace(gray, faces[best]);
        double score = compareFace(cur, g_faceTemplate);
        // 阈值可按实际调，0.6~0.8 之间
        if (score > 0.70 && state == 0) {
            state = 1;
            printf("face matched (%.2f), send open cmd\n", score);
            serial.write("open", 4);
            serial.flush();
        }
    }

    imshow("image", src);

    // 键盘：e=录入，q=退出
    int key = waitKey(1);
    if (key == 'e' || key == 'E') {
        enrollCurrentFace(gray);
    } else if (key == 'q' || key == 'Q') {
        exit(0);
    }
}

int main(int argc, char *argv[])
{
    QCoreApplication a(argc, argv);

    // 启动时尝试加载已录入的人脸
    loadTemplate();

    QTimer timer;
    timer.start(25);
    QObject::connect(&timer, &QTimer::timeout, globalSlot);

    serial.setPortName("COM6");
    serial.setBaudRate(QSerialPort::Baud115200);
    serial.setDataBits(QSerialPort::Data8);
    serial.setStopBits(QSerialPort::OneStop);
    serial.setParity(QSerialPort::NoParity);
    if (!serial.open(QIODevice::ReadWrite)) {
        qDebug() << "open err:" << serial.errorString();
        return -1;
    }
    QObject::connect(&serial, &QSerialPort::readyRead, serialSlot);

    return a.exec();
}

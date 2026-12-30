#-------------------------------------------------
#
# Project created by QtCreator 2026-12-26T15:10:08
#
#-------------------------------------------------

QT       += core serialport

QT       -= gui

TARGET = demo
CONFIG   += console
CONFIG   -= app_bundle

TEMPLATE = app


SOURCES += main.cpp
INCLUDEPATH += E:/opencv/opencv3.4-install/install/include
INCLUDEPATH += E:/opencv/opencv3.4-install/install/include/opencv
INCLUDEPATH += E:/opencv/opencv3.4-install/install/include/opencv2
LIBS += E:/opencv/opencv3.4-install/install/x86/mingw/lib/libopencv_*.a


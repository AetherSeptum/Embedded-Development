# Embedded-Development

Embedded development study projects: Qt desktop applications and STM32G030 firmware.

## Structure

- `Qt_project/`
  - `click/` — Qt Widgets project (dialog)
  - `demo/`, `demo1/` — Qt demo projects
  - `_ppt_work/` — scripts for generating project slides
- `ST_project/`
  - `Demo/` — STM32CubeIDE project for STM32G030C8T6 (HAL, GPIO + USART)
  - `G030底板原理图.pdf` — G030 base board schematic
  - `G030核心板原理图.pdf` — G030 core board schematic
- `docs/`
  - `ai-vision-control/README.md` — 课程笔记《AI机器视觉智控系统》（Qt + OpenCV + STM32G030，含 134 张截图）
    - `ai-vision-control/images/` — 文档内的全部截图

## Build

- Qt projects: open the `.pro` file in Qt Creator (built with Qt 5.4.0 MinGW 32-bit).
- STM32 project: open `ST_project/Demo` in STM32CubeIDE.

Build outputs, IDE metadata and machine-specific user settings are ignored via `.gitignore`.

# 构建 Harmony：一款蓝牙音箱兼磁流体可视化装置

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/harmony", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "HarmonyGuide-card", alt: "The assembled Harmony Bluetooth speaker and ferrofluid visualizer.")
}

构建并烧录 Harmony，这是一个用 Swift 编写的 Raspberry Pi Pico W 固件，它可以串流蓝牙音频并驱动磁流体可视化装置。

## 概述

Harmony 与 Pico SDK 的 CMake 构建系统集成，这一点与 <doc:RPiPicoWBlinkGuide> 类似，但它还结合了多个额外的子系统：用于经典蓝牙及 A2DP/AVRCP 协议规范（profile）的 BTstack、一个 SBC 音频解码器、一条由 PIO 驱动的 I2S 音频管线、一个正交编码器和按钮输入，以及一个 WS2812 LED 灯带驱动，这些全部用 Swift 编写。物料清单和硬件组装细节请参阅 `harmony/README.md`。

> Note: 本示例使用的是 Pico SDK 的 CMake 构建系统，而不是裸机设置。本示例所基于的 CMake 与 Pico SDK 集成方式，请参阅 <doc:RPiPicoGuide>。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 安装依赖

- [pico-sdk](https://github.com/raspberrypi/pico-sdk.git) 的一份检出，并检出其 git 子模块。
- [pico-extras](https://github.com/raspberrypi/pico-extras.git) 的一份检出。
- CMake。
- [Arm 嵌入式工具链](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads)。
- [OpenOCD](https://openocd.org/)，用于通过 Pico 的调试端口进行烧录。

## 构建项目

进入示例目录，设置所需的环境变量，并配置构建：

```shell
$ cd harmony
$ export PICO_BOARD=pico_w
$ export PICO_SDK_PATH='<path-to-your-pico-sdk>'
$ export PICO_EXTRAS_PATH='<path-to-your-pico-extras>'
$ export PICO_TOOLCHAIN_PATH='<path-to-the-arm-toolchain>'
$ cmake -B build -G Ninja . -DCMAKE_EXPORT_COMPILE_COMMANDS=On
```

构建项目：

```shell
$ cmake --build build
```

## 在设备上运行

用 USB 将 Pico 连接到你的 Mac，并在插入时按住 BOOTSEL 按钮，使其进入 BOOTSEL 模式。使用 OpenOCD 烧录固件：

```shell
$ openocd -f interface/cmsis-dap.cfg -f target/rp2040.cfg -c "adapter speed 5000" -c "program build/app.elf verify reset exit"
```

设备重启后，通过蓝牙与它配对并串流音频，就能听到扬声器播放的声音，同时磁流体显示装置会随音乐作出反应。

## 监视 UART 输出

使用串口终端程序连接到 Pico 的 UART，例如 macOS 内置的 `screen`：

```shell
$ screen /dev/cu.usbmodem<...> 115200
```

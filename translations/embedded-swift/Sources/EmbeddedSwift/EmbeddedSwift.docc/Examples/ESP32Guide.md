# 让 ESP32 上的 LED 闪烁

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/esp32-led-blink-sdk", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "ESP32Guide-card", alt: "An ESP32-C6-Bug board with its onboard LED lit.")
}

使用 ESP-IDF SDK，在基于 RISC-V 的 ESP32 设备上运行一个让 LED 闪烁的 Swift 程序。

## 概述

本示例演示了如何使用 CMake 与 ESP-IDF SDK 集成，并结合标准 GPIO 库从 Swift 中控制 LED。目标开发板是 ESP32-C6-Bug，它在 GPIO 引脚 8 上有一个板载 LED。任何基于 RISC-V 的 Espressif 芯片都可以使用。

Swift 代码由两部分组成：一个封装了 ESP-IDF GPIO API 的轻量 `Led` 结构体，以及一个在无限循环中切换 LED 状态的 `app_main` 入口点（ESP-IDF 应用程序的标准 C 入口点）：

```swift
@_cdecl("app_main")
func main() {
    let led = Led(gpioPin: 8)
    var ledValue = false
    while true {
        led.setLed(value: ledValue)
        ledValue.toggle()
        vTaskDelay(500 / (1000 / UInt32(configTICK_RATE_HZ)))
    }
}
```

## 安装 ESP-IDF

按照 [ESP-IDF“快速入门”指南](https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32c6/get-started/index.html)设置 [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/) 开发环境。

> Important: 请专门针对基于 RISC-V 的 Espressif 芯片配置你的环境。嵌入式 Swift 不支持基于 Xtensa 的产品。

在加入 Swift 之前，请先确认你的环境能够构建标准的 C/C++ 示例项目。一个不错的测试方法是构建并运行 ESP-IDF 中的 `get-started/blink` 示例。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它应当报告“6.2-dev”或更新的开发快照。

## 构建项目

执行（source）ESP-IDF 环境脚本，使 `idf.py` 在你的 shell 中可用：

```shell
$ . <path-to-esp-idf>/export.sh
```

进入示例目录并设置目标开发板。支持任何基于 RISC-V 的 Espressif 芯片：

```shell
$ cd esp32-led-blink-sdk
$ idf.py set-target esp32c6  # or esp32c3, esp32p4, etc.
```

构建项目：

```shell
$ idf.py build
```

## 在设备上运行

用 USB 将 ESP32 开发板连接到你的 Mac。如果你需要串口输出，请将 USB-UART 转换器的 RX 引脚连接到开发板上的 TX0 引脚，并将两者的 GND 引脚连接在一起。

烧录固件：

```shell
$ idf.py flash
```

GPIO 引脚 8 上的 LED 会反复闪烁，每 500 毫秒切换一次。如果你的开发板在引脚 8 上没有板载 LED，请在该引脚上连接一个外部 LED。

## 使用 Wokwi 进行模拟

如果你没有实体设备，可以直接在 VS Code 中模拟运行固件。具体步骤如下：

1. 按上文所示构建项目，生成固件二进制文件。
2. 安装 [Wokwi for VS Code](https://docs.wokwi.com/vscode/getting-started/) 扩展。
3. 在 VS Code 中打开 `diagram.json` 文件。
4. 点击 Play 按钮开始模拟。
5. 随时点击 Pause 按钮即可冻结模拟，并检查 GPIO 引脚的当前状态。

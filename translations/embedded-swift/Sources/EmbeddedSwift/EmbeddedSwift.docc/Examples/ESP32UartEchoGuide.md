# 在 ESP32 上回显 UART 输入

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/esp32-uart-echo", purpose: download, label: "Open on GitHub")
}

使用 ESP-IDF SDK，在基于 RISC-V 的 ESP32 设备上运行一个 Swift UART 回显程序。

## 概述

本示例演示了如何从 Swift 中使用 ESP-IDF UART 驱动来构建一个简单的回显应用。它将 ESP-IDF UART API 封装在一个便于 Swift 使用的 `Uart` 结构体中，并将 Swift 的标准 I/O（`print()` 和 `readLine()`）重定向到一个自定义的 UART 端口，从而让普通的 Swift 控制台代码通过串口连接进行通信。目标芯片是 ESP32-C6，但任何基于 RISC-V 的 Espressif 芯片都可以使用。

这段 Swift 代码在 GPIO20（TX）和 GPIO19（RX）上初始化 UART1，将 `stdin`/`stdout`/`stderr` 重定向到该端口，并将读取到的每一行回显给发送方：

```swift
@_cdecl("app_main")
func main() {
  print("Hello from Swift on ESP32-C6!")  // This will be printed to the console

  // Initialize UART1 with TX on GPIO20 and RX on GPIO19
  let uart = Uart(portNum: 1, txPin: 20, rxPin: 19)

  uart.redirectStdio()

  while let line = readLine(strippingNewline: false) {
    print(line, terminator: "")
  }
}
```

## 安装 ESP-IDF

按照 [ESP-IDF“快速入门”指南](https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32c6/get-started/index.html)设置 [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/) 开发环境。

> Important: 请专门针对基于 RISC-V 的 Espressif 芯片配置你的环境。嵌入式 Swift 不支持基于 Xtensa 的产品。

在加入 Swift 之前，请先确认你的环境能够构建标准的 C/C++ 示例项目。一个不错的测试方法是构建并运行 ESP-IDF 中的 `get-started/hello_world` 示例。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它应当报告“6.2-dev”或更新的开发快照。

## 构建项目

执行（source）ESP-IDF 环境脚本，使 `idf.py` 在你的 shell 中可用：

```shell
$ . <path-to-esp-idf>/export.sh
```

进入示例目录并设置目标开发板。支持任何基于 RISC-V 的 Espressif 芯片：

```shell
$ cd esp32-uart-echo
$ idf.py set-target esp32c6  # or esp32c3, esp32p4, etc.
```

构建项目：

```shell
$ idf.py build
```

## 在设备上运行

用 USB 将 ESP32 开发板连接到你的 Mac。然后将 USB-UART 转换器连接到所配置的 UART 引脚（以 ESP32-C6 为例）：

- 开发板上的 TX（GPIO20）连接到 USB-UART 转换器上的 RX
- 开发板上的 RX（GPIO19）连接到 USB-UART 转换器上的 TX
- 开发板上的 GND 连接到 USB-UART 转换器上的 GND

烧录固件：

```shell
$ idf.py flash
```

打开一个串口终端，以 115200 波特率连接到 USB-UART 转换器：

```shell
$ picocom -b 115200 /dev/ttyUSB0
```

输入一些文本并按下回车键。开发板会将文本回显给你。

## 修改配置

`Main.swift` 中默认的 UART 配置使用 UART1，以 GPIO20 作为 TX、GPIO19 作为 RX，波特率为 115200。要更改这些设置，请修改 `Main.swift` 中 `Uart` 的初始化代码：

```swift
let uart = Uart(portNum: 1, txPin: 20, rxPin: 19, baudRate: 115200)
```

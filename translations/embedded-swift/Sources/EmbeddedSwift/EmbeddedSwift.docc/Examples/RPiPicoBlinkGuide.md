# 让 Raspberry Pi Pico 上的 LED 闪烁摩尔斯电码

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico-blink", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "RPiPicoBlinkGuide-card", alt: "A Raspberry Pi Pico board.")
}

在 Raspberry Pi Pico 上运行一个裸机 Swift 程序，用板载 LED 以摩尔斯电码拼出“Hello Swift!”，无需任何 SDK 或操作系统。

## 概述

本示例演示了如何在不依赖 Pico SDK 的情况下，从零开始为 Raspberry Pi Pico 的 RP2040 芯片构建一个裸机嵌入式 Swift 内核镜像。该包提供了自己的 `RP2040` 硬件抽象层，用于封装芯片的内存映射寄存器（GPIO、时钟、复位、SIO 模块等），还提供了一个 `crt0.S` 启动文件，以及一个使用自定义 Mach-O 工具集构建的 `Package.swift`，其构建结果会被转换为 UF2 固件格式。针对同一块开发板、基于 CMake 的 Pico SDK 方案，请参阅 <doc:RPiPicoGuide>。

`Application` 入口点将 LED 引脚配置为输出，然后无限循环，用点和划闪烁出消息：

```swift
import RP2040

@main
struct Application {
  static var board: RP2040! = nil

  static func main() {
    board = RP2040()
    board.setMode(.output, pin: .d22)

    let str: StaticString = "Hello Swift!"
    while true {
      str.withUTF8Buffer { buffer in
        for ch in buffer {
          emit(ch)
        }
        delay(7)
      }
    }
  }
}
```

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 构建项目

进入示例目录并构建：

```shell
$ cd rpi-pico-blink
$ make
```

Makefile 使用自定义的 `armv6m-apple-none-macho` 三元组和工具集来驱动 `swift build`，然后使用 `Tools/macho2uf2.py` 将生成的 Mach-O 二进制文件转换为 UF2 固件格式。

## 在设备上运行

用 USB 将 Pico 开发板连接到你的 Mac，并确保它处于 USB 大容量存储固件上传模式（在插入开发板的同时按住 BOOTSEL 按钮，或者确保闪存中尚未包含有效的固件）。

将 UF2 固件复制到已挂载的卷中：

```shell
$ cp .build/armv6m-apple-none-macho/release/Application.uf2 /Volumes/RP2040
```

板载 LED 会以摩尔斯电码反复闪烁出这条消息。

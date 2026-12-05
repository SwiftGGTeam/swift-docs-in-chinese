# 让 STM32F746G-DISCO 上的 LED 闪烁

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/stm32-blink", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "STM32BlinkGuide-card", alt: "An STM32F746G-DISCO board with its onboard LED lit.")
}

运行一个裸机 Swift MMIO 程序，让 STM32F746G-DISCO 开发板上的 LED 闪烁，无需任何厂商 SDK 或外部工具链。

## 概述

本示例演示了如何为 STM32F746G-DISCO 开发板构建一个裸机嵌入式 Swift 内核镜像：使用 `svd2swift` 生成寄存器定义，并通过 Swift MMIO 直接驱动 GPIO 外设。整个固件仅凭示例目录中的代码即可构建。关于如何从零开始搭建一个类似的裸机 STM32 项目，请参阅 <doc:STM32BaremetalGuide> 中的完整演练。

<img src="https://github.com/swiftlang/swift-embedded-examples/assets/1186214/739e98fd-a438-4a64-a7aa-9dddee25034b">

`Application` 入口点为 GPIO 端口 I 启用时钟，将引脚 I1 配置为推挽输出，并在无限循环中切换其状态：

```swift
import STM32F7X6
import Support

@main
struct Application {
  static func main() {
    rcc.ahb1enr.modify { rw in
      rw.raw.gpioien = 1
    }

    gpioi.moder.modify { $0.raw.moder1 = 0b1 }
    gpioi.otyper.modify { $0.raw.ot1 = 0b0 }
    gpioi.ospeedr.modify { $0.raw.ospeedr1 = 0b00 }
    gpioi.pupdr.modify { $0.raw.pupdr1 = 0b10 }

    var enable = false
    while true {
      gpioi.odr.modify { rw in
        rw.raw.odr1 = enable ? 1 : 0
      }
      enable.toggle()
      delay(milliseconds: 100)
    }
  }
}
```

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。

## 安装依赖

安装 [`stlink`](https://github.com/stlink-org/stlink) 命令行工具，例如使用 `brew install stlink`。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 构建项目

进入示例目录并构建：

```shell
$ cd stm32-blink
$ make
```

Makefile 使用自定义的 `armv7em-apple-none-macho` 三元组和工具集来驱动 `swift build`，然后从生成的 Mach-O 可执行文件中提取出原始二进制文件。

## 在设备上运行

通过 ST-LINK USB 端口将 STM32F746G-DISCO 开发板连接到你的 Mac。烧录固件：

```shell
$ st-flash --reset write .build/armv7em-apple-none-macho/release/Application.bin 0x08000000
```

RESET 按钮旁边的绿色 LED 会以规律的模式闪烁。

## 检查二进制文件大小

编译并链接后的二进制文件非常小，这表明嵌入式 Swift 不会在生成的程序中包含不必要的代码或数据：

```console
$ size -m .build/armv7em-apple-none-macho/release/Application
Segment __TEXT: 656
  Section __text: 142
  total 142
Segment __VECTORS: 456
  Section __text: 456
  total 456
Segment __LINKEDIT: 188
total 1300
```

这个二进制文件只包含 142 字节的代码。最终固件的大小主要由 CPU 所需的向量表决定。在生成最终的 `.bin` 文件时，`__LINKEDIT` 段会被丢弃，最终文件大小为 1168 字节：

```console
$ cat .build/armv7em-apple-none-macho/release/Application.bin | wc -c
    1168
```

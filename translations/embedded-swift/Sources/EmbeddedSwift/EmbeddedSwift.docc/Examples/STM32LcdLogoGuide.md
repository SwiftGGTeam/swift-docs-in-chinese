# 在 STM32F746G-DISCO 的 LCD 上显示 Swift 标志动画

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/stm32-lcd-logo", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "STM32LcdLogoGuide-card", alt: "A Swift logo rendered on the STM32F746G-DISCO's onboard LCD panel.")
}

运行一个裸机 Swift 程序，驱动 STM32F746G-DISCO 的板载 LCD 面板，在渐变的背景上显示一个四处弹跳的 Swift 标志动画。

## 概述

本示例演示了如何在不依赖 SDK 的情况下，直接通过 Swift MMIO 配置 STM32F7 的 LTDC（LCD-TFT 显示控制器）外设。它设置了一个颜色渐入渐出的背景层，以及一个包含 Swift 标志像素数据的前景层，该标志会在屏幕上四处弹跳。

<img src="https://github.com/swiftlang/swift-embedded-examples/assets/1186214/9e117d81-e808-493e-a20c-7284ea630f37">

`Application` 入口点配置闪存等待周期和 LTDC 时钟，然后无限循环，移动标志图层并调整背景颜色：

```swift
import STM32F7X6
import Support

@main
struct Application {
  static func main() {
    configureFlash()
    initializeLTCD()
    ltdc.configure()

    var logoPosition = Point(x: 100, y: 100)
    var logoDelta = Point(x: 1, y: 1)

    while true {
      delay(milliseconds: 10)

      if logoPosition.x <= 0 || logoPosition.x >= maxLogoPosition.x {
        logoDelta.x *= -1
      }
      if logoPosition.y <= 0 || logoPosition.y >= maxLogoPosition.y {
        logoDelta.y *= -1
      }
      logoPosition = logoPosition.offset(by: logoDelta)
      ltdc.set(layer: 1, position: logoPosition)
    }
  }
}
```

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。如果需要一个更简单的、只切换 GPIO 引脚的裸机 STM32F746G-DISCO 示例，请参阅 <doc:STM32BlinkGuide>。

## 安装依赖

安装 [`stlink`](https://github.com/stlink-org/stlink) 命令行工具，例如使用 `brew install stlink`。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 构建项目

进入示例目录并构建：

```shell
$ cd stm32-lcd-logo
$ make
```

## 在设备上运行

通过 ST-LINK USB 端口将 STM32F746G-DISCO 开发板连接到你的 Mac。烧录固件：

```shell
$ st-flash --reset write .build/armv7em-apple-none-macho/release/Application.bin 0x08000000
```

LCD 显示屏会在渐变的背景上显示一个弹跳的 Swift 标志动画，同时用户 LED 会闪烁。

## 检查二进制文件大小

编译并链接后的二进制文件大约为 14 KB，其中约 3.5 KB 是代码，10 KB 是标志的像素数据：

```console
$ size -m .build/armv7em-apple-none-macho/release/Application
Segment __TEXT: 14376
  Section __text: 3604
  Section __const: 10000
  total 13604
Segment __DATA: 8
  Section __nl_symbol_ptr: 4
  Section __data: 4
  total 8
Segment __VECTORS: 456
  Section __text: 456
  total 456
Segment __LINKEDIT: 1056
total 15896
```

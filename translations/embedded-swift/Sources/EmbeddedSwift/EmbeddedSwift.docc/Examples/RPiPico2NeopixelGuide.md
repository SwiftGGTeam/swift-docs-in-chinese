# 在 Raspberry Pi Pico 2 上驱动 NeoPixel LED

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico2-neopixel", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "RPiPico2NeopixelGuide-card", alt: "A SparkFun Pro Micro RP2350 board with its RGB LED glowing red.")
}

运行一个裸机 Swift 程序，通过 RP2350 的 PIO 模块驱动 WS2812 NeoPixel RGB LED，无需任何 SDK 或操作系统。

## 概述

本示例演示了如何在不依赖 Pico SDK 的情况下，直接基于 Swift MMIO 寄存器定义对 RP2350 的 PIO（可编程 I/O）外设进行编程。一个手工汇编的小型 PIO 程序负责驱动 WS2812 协议中对时序敏感的单线信号，而 CPU 则将像素数据送入 PIO 的 TX FIFO。本示例以“SparkFun Pro Micro - RP2350”开发板为目标，但也适用于其他 RP2350 开发板。

`configurePio` 函数加载 WS2812 PIO 程序并配置其时钟分频器和引脚映射，`pioWritePixel` 则将单个像素的颜色送入状态机的 FIFO：

```swift
func pioWritePixel(_ hsv: HSV8Pixel) {
  let rgb = RGB8Pixel(hsv)

  // Pixels need to be G R B 0 left to right.
  let ws2812Value: UInt32 =
    UInt32(rgb.green) << 24 | UInt32(rgb.red) << 16 | UInt32(rgb.blue) << 8

  func txFifoFull() -> Bool {
    pio0.fstat.read().raw.txfull & 0x1 != 0
  }

  while txFifoFull() {}

  pio0.txf[0].write { w in
    w.raw.txf0 = ws2812Value
  }
}
```

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 设置配置

本示例将驱动 NeoPixel 的 GPIO 引脚硬编码在 `Application.swift` 中的 `LED_PIN` 常量里。“SparkFun Pro Micro - RP2350”无需任何修改，但其他开发板需要调整这个常量以匹配其接线：

```diff
-let LED_PIN: UInt32 = 25
+let LED_PIN: UInt32 = 18
```

## 构建项目

进入示例目录并构建：

```shell
$ cd rpi-pico2-neopixel
$ make
```

## 在设备上运行

用 USB 将 Pico 2 开发板连接到你的 Mac，并确保它处于 USB 大容量存储固件上传模式（在插入开发板的同时按住 BOOTSEL 按钮，或者确保闪存中尚未包含有效的固件）。

将 UF2 固件复制到已挂载的卷中：

```shell
$ cp .build/armv7em-apple-none-macho/release/Application.uf2 /Volumes/RP2350
```

RGB LED 会沿着色轮依次变换颜色。

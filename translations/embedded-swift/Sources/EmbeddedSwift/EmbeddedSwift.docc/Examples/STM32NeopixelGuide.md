# 在 STM32F746G-DISCO 上驱动 NeoPixel LED 灯带

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/stm32-neopixel", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "STM32NeopixelGuide-card", alt: "An STM32F746G-DISCO board driving a lit WS2812 NeoPixel LED strip.")
}

运行一个裸机 Swift 程序，借助 DMA，通过 STM32F746G-DISCO 开发板的 SPI 外设驱动 NeoPixel WS2812 LED 灯带。

## 概述

本示例演示了如何重新配置 STM32F7 的 PLL，使 SPI 时钟频率与 WS2812 协议的位时序相匹配，然后将 SPI2 外设与 DMA 结合使用，在不阻塞 CPU 的情况下移位输出像素数据。除了这块探索板（discovery board）之外，本示例还需要额外的硬件：一个 3.3V 转 5V 的电平转换器（例如 TI TXB0104）、一条 NeoPixel WS2812 或兼容的 LED 灯带、一块面包板，以及一个 5V 电源。

<img src="https://github.com/swiftlang/swift-embedded-examples/assets/1186214/9c5d8f74-f8aa-4632-831e-212a3e35e75a">

按照此原理图连接各个元件。建议在 LED 灯带的电源两端并联一个电容：

![STM32F746G-DISCO、电平转换器和 NeoPixel 灯带的接线原理图。](STM32NeopixelGuide-schematic.png)

`Application` 入口点重新配置 PLL，启用 SPI2 和 DMA1 外设，然后使用 `SPINeoPixel` 驱动在灯带上呈现彩虹动画图案：

```swift
import STM32F7X6
import Support

@main
public struct Application {
  public static func main() {
    // ... clock, PLL, and GPIO configuration ...

    print("Hello Swift!")
    var neoPixel = SPINeoPixel(dma: dma1, spi: spi2, pixelCount: 60)
    while true {
      neoPixel.rainbow()
      neoPixel.draw()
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
$ cd stm32-neopixel
$ make
```

## 在设备上运行

按照上面的原理图连接电平转换器和 LED 灯带。通过 ST-LINK USB 端口将 STM32F746G-DISCO 开发板连接到你的 Mac。烧录固件：

```shell
$ st-flash --reset write .build/armv7em-apple-none-macho/release/Application.bin 0x08000000
```

LED 灯带会亮起，并缓慢呈现颜色渐变动画。

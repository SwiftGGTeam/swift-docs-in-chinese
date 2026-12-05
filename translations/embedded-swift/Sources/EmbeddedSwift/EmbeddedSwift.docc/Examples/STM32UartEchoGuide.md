# 在 STM32F746G-DISCO 上回显 UART 输入

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/stm32-uart-echo", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "STM32UartEchoGuide-card", alt: "A terminal echoing UART input from the STM32F746G-DISCO.")
}

运行一个裸机 Swift 程序，在 STM32F746G-DISCO 开发板上回显 UART1 的输入，无需任何厂商 SDK 或外部工具链。

## 概述

本示例演示了如何在不依赖 SDK 的情况下，直接通过 Swift MMIO 驱动 STM32F7 的 USART 外设。这段 Swift 代码在引脚 A9（TX）和 B7（RX）上配置 UART1，将 `print()` 和 C 的 `putchar` 入口点重定向到该端口，并将收到的每个字节通过线路回传。

```swift
import STM32F7X6
import Support

@main
public struct Application {
  public static func main() {
    // ... clock and GPIO configuration ...

    usart1.cr1.modify { rw in
      rw.raw.ue = 1  // Enable USART 1
      rw.raw.re = 1  // Enable RX
      rw.raw.te = 1  // Enable TX
    }

    print("Hello Swift!")

    while true {
      waitRxBufferFull()
      let byte = rx()
      tx(value: byte)
      waitTxBufferEmpty()
    }
  }
}

@_cdecl("putchar")
public func putchar(_ value: CInt) -> CInt {
  waitTxBufferEmpty()
  tx(value: UInt8(value))
  waitTxBufferEmpty()
  return 0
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
$ cd stm32-uart-echo
$ make
```

## 在设备上运行

通过 ST-LINK USB 端口将 STM32F746G-DISCO 开发板连接到你的 Mac。开发板的 ST-LINK 接口会在 `/dev` 下提供一个“usbmodem”串口设备。打开一个连接到该设备的串口终端，例如使用 macOS 内置的 `screen` 程序：

```shell
$ screen /dev/cu.usbmodem<...> 115200
```

烧录固件：

```shell
$ st-flash --reset write .build/armv7em-apple-none-macho/release/Application.bin 0x08000000
```

终端会显示一条“Hello Swift!”消息。在终端中输入的每个字符都会被回显，因为开发板会通过同一个 UART 连接进行回复。

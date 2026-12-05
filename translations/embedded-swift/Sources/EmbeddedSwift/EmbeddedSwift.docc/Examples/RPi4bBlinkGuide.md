# 让 Raspberry Pi 4B 上的 LED 闪烁

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-4b-blink", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "RPi4bBlinkGuide-card", alt: "A Raspberry Pi 4B board.")
}

运行一个裸机 Swift MMIO 程序，让 Raspberry Pi 4B 的状态 LED 闪烁，无需任何 SDK 或操作系统。

## 概述

本示例演示了如何使用 Swift MMIO 进行类型安全的寄存器访问，在不依赖 SDK 的情况下，为 Raspberry Pi 4B 构建一个裸机嵌入式 Swift 内核镜像。这段 Swift 代码会切换开发板上的绿色（ACT）状态 LED，该 LED 通过 BCM2711 的 GPIO 控制器连接到 GPIO42。

GPIO 寄存器被描述为 Swift MMIO 寄存器类型，而 `Application` 入口点会将该引脚配置为输出，并在无限循环中切换其状态：

```swift
@RegisterBlock
struct GPIO {
  @RegisterBlock(offset: 0x200020)
  var gpset1: Register<GPSET1>
  @RegisterBlock(offset: 0x20002c)
  var gpclr1: Register<GPCLR1>
  @RegisterBlock(offset: 0x200010)
  var gpfsel4: Register<GPFSEL4>
}

let gpio = GPIO(unsafeAddress: 0xFE00_0000)

@main
struct Application {
  static func main() {
    setLedOutput()
    while true {
      ledOn()
      delay()
      ledOff()
      delay()
    }
  }
}
```

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 准备 SD 卡

准备一张装有 Raspberry Pi OS 的 SD 卡，这样所需的引导分区和配置文件就已经存在了。由于本示例会替换 `kernel8.img`，如果你之后还需要使用其中的 Linux 系统，请先备份 SD 卡上的 `kernel8.img` 和 `config.txt`。

## 构建项目

进入示例目录并构建：

```shell
$ cd rpi-4b-blink
$ make
```

这会生成 `.build/aarch64-none-none-elf/release/Application.bin`，它是从构建出的 ELF 可执行文件中提取出的原始内核镜像。

## 在设备上运行

将内核镜像复制到 SD 卡的引导分区，替换现有的 `kernel8.img`：

```shell
$ cp .build/aarch64-none-none-elf/release/Application.bin /Volumes/bootfs/kernel8.img
```

如果原先安装的操作系统不是 64 位的，请在引导分区上的 `config.txt` 中设置 `arm_64bit=1`。

将 SD 卡插入 Raspberry Pi 4B 并接通电源。启动过程结束后，绿色（ACT）LED 会以规律的模式闪烁。

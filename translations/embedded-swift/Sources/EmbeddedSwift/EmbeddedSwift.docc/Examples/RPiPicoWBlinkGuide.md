# 使用 Pico SDK 让 Raspberry Pi Pico W 上的 LED 闪烁摩尔斯电码

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-picow-blink-sdk", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "RPiPicoWBlinkGuide-card", alt: "A Raspberry Pi Pico W board.")
}

在 Raspberry Pi Pico W 或 Pico 2 W 上运行一个 Swift 程序，借助 Pico SDK 的 Wi-Fi 芯片驱动，以摩尔斯电码发出“SOS”信号。

## 概述

本示例演示了如何在支持 Wi-Fi 的 Pico 开发板上与 Pico SDK 的 CMake 构建系统集成。与普通的 Raspberry Pi Pico 不同，Pico W 和 Pico 2 W 的 LED 并没有直接连接到 GPIO 引脚，而是连接在板载的 CYW43439 无线芯片上，因此需要通过 `cyw43_arch` 驱动而不是常规的 GPIO API 来控制 LED。本示例针对不带 Wi-Fi 的 Pico 所基于的 CMake 与 Pico SDK 集成方式，请参阅 <doc:RPiPicoGuide>。

Swift 代码先初始化 Wi-Fi 芯片驱动，然后在循环中切换 LED 状态，用点和划拼出“SOS”：

```swift
@main
struct Main {
  static func main() {
    let led = UInt32(CYW43_WL_GPIO_LED_PIN)
    if cyw43_arch_init() != 0 {
      print("Wi-Fi init failed")
      return
    }
    let dot = {
      cyw43_arch_gpio_put(led, true)
      sleep_ms(250)
      cyw43_arch_gpio_put(led, false)
      sleep_ms(250)
    }
    let dash = {
      cyw43_arch_gpio_put(led, true)
      sleep_ms(500)
      cyw43_arch_gpio_put(led, false)
      sleep_ms(250)
    }
    while true {
      dot(); dot(); dot()
      dash(); dash(); dash()
      dot(); dot(); dot()
    }
  }
}
```

## 安装依赖

- 一块 Raspberry Pi Pico W 或 Pico 2 W 开发板。如果你手上是普通的 Pico（非 W 版），请改为参阅 <doc:RPiPicoGuide> 或 [rpi-pico-blink-sdk](https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico-blink-sdk) 示例。
- 按照 [Pico“入门”指南](https://datasheets.raspberrypi.com/pico/getting-started-with-pico.pdf)中的步骤进行设置。具体来说，你需要：
  - [pico-sdk](https://github.com/raspberrypi/pico-sdk.git) 的一份检出，并检出其 git 子模块。
  - [pico-examples](https://github.com/raspberrypi/pico-examples.git) 的一份检出。
  - CMake。
  - [Arm 嵌入式工具链](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads)。

在加入 Swift 之前，请先确认你的环境能够构建标准的 C/C++ 示例项目。一个不错的测试方法是构建并运行 pico-examples 中的“blink”示例。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。

## 构建项目

进入示例目录，设置所需的环境变量，并配置构建：

```shell
$ cd rpi-picow-blink-sdk
$ export PICO_BOARD=pico_w  # or pico2_w
$ export PICO_SDK_PATH='<path-to-your-pico-sdk>'
$ export PICO_TOOLCHAIN_PATH='<path-to-the-arm-toolchain>'
$ cmake -B build -G Ninja . -DCMAKE_EXPORT_COMPILE_COMMANDS=On
```

构建项目：

```shell
$ cmake --build build
```

## 在设备上运行

用 USB 将 Pico W 开发板连接到你的 Mac，并确保它处于 USB 大容量存储固件上传模式（在插入开发板的同时按住 BOOTSEL 按钮，或者确保闪存中尚未包含有效的固件）。

将 UF2 固件复制到已挂载的卷中：

```shell
$ cp build/swift-blinky.uf2 /Volumes/RP2040  # or /Volumes/RP2350 for Pico 2 W
```

LED 会以摩尔斯电码反复闪烁出“SOS”图案。

# 使用 Zephyr 让 Nordic nRF 上的 LED 闪烁

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/nrfx-blink-sdk", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "nRFBlinkGuide-card", alt: "An nRF52840-DK board with its onboard LED lit.")
}

使用 Zephyr RTOS SDK，在 Arm Cortex-M nRF 开发板上运行一个让 LED 闪烁的 Swift 程序。

## 概述

本示例演示了如何使用 CMake 和 West 与 Zephyr SDK 集成，以及如何在 Zephyr 及其库之上构建 Swift 固件应用程序。本示例已在 nRF52840-DK 开发板上测试过，但也适用于其他 Zephyr 支持的开发板。

<img src="https://github.com/swiftlang/swift-embedded-examples/assets/1186214/ae3ff153-dd33-4460-8a08-4eac442bf7b0">

这段 Swift 代码使用 Zephyr 的 GPIO API 切换开发板的 LED，由 Zephyr 的 Swift 集成所要求的 `static func main()` 入口点驱动：

```swift
@main
struct Main {
  static func main() {
    // Note: & in Swift is not the "address of" operator, but on a global variable declared in C
    // it will give the correct address of the global.
    gpio_pin_configure_dt(
      &led0, GPIO_OUTPUT | GPIO_OUTPUT_INIT_HIGH | GPIO_OUTPUT_INIT_LOGICAL)
    while true {
      gpio_pin_toggle_dt(&led0)
      k_msleep(100)
    }
  }
}
```

## 安装 Zephyr

下载并安装 [Zephyr](https://docs.zephyrproject.org/latest/)，并按照 [Zephyr 入门指南](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)确保你已经做好了使用它进行开发的准备。具体来说，你需要：

- CMake、Ninja 及其他构建工具。
- West 构建系统。
- 一个用于 Zephyr 的 Python 虚拟环境。
- Zephyr SDK/工具链。
- 适用于你所用开发板的主机端烧录/调试工具。例如，nRF52840-DK 开发板需要 [nRF Util](https://www.nordicsemi.com/Products/Development-tools/nRF-Util)。

在加入 Swift 之前，请先确认你的环境能够构建标准的 C/C++ 示例项目。一个不错的测试方法是构建并运行 Zephyr 中的“simple/blink”示例。

关于 Swift 如何与 Zephyr 的 CMake 和 West 构建系统集成的更多细节，请参阅 <doc:IntegrateWithZephyr>。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功，并确保它报告的是“6.2-dev”或更新的开发快照。

## 构建项目

激活 Zephyr 虚拟环境，然后构建程序，并通过 `-DBOARD=...` CMake 设置指定目标开发板：

```shell
$ cd nrfx-blink-sdk
$ source ~/zephyrproject/.venv/bin/activate
(.venv) cmake -B build -G Ninja -DBOARD=nrf52840dk/nrf52840 -DUSE_CCACHE=0 .
(.venv) cmake --build build
```

## 在设备上运行

用 USB 线连接开发板上的 J-Link 接口，将 nRF52840-DK 开发板连接到你的 Mac。

使用 `nrfutil device` 命令上传并运行固件：

```shell
(.venv) nrfutil device program --firmware build/zephyr/zephyr.hex
(.venv) nrfutil device fw-verify --firmware build/zephyr/zephyr.hex
(.venv) nrfutil device reset
```

绿色 LED 会按某种模式闪烁。

# 在 STM32F746G-DISCO 上运行 LVGL

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/stm32-lvgl", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "STM32LvglGuide-card", alt: "An LVGL user interface running on the STM32F746G-DISCO's LCD.")
}

在 STM32F746G-DISCO 开发板上运行一个完整的图形化 Swift 固件，在板载 LCD 上驱动支持触摸输入的 LVGL 用户界面。

## 概述

本示例演示了一个完整的裸机图形应用程序：它使用 `lld` 和自定义链接器脚本来链接 ELF 二进制文件，而不是像其他 STM32 示例那样使用 Mach-O 工具链，因此它在 macOS 和 Linux 主机上的构建方式完全相同。它使用 LLVM Embedded Toolchain for Arm 和用于界面渲染的 LVGL 图形库，并完全通过 Swift 和 C 启动代码来配置 STM32F746G 的 DRAM、LCD、触摸面板、GPIO 引脚和中断，不依赖任何其他 SDK 或库。

![运行在 STM32F746G-DISCO 的 LCD 上的 LVGL 用户界面。](STM32LvglGuide-hero.gif)

在开发板上驱动 LVGL 界面的同一套“业务逻辑”代码，也可以在主机操作系统上的“模拟器”中运行，该模拟器通过 SDL 渲染界面，因此无需硬件就可以开发和迭代界面代码。

> Note: 这是一个裸机示例——不涉及任何 SDK 或操作系统。关于裸机嵌入式 Swift 开发的一般性指导，请参阅 <doc:Baremetal>。如果需要一个简单得多的、只切换 GPIO 引脚的裸机 STM32F746G-DISCO 示例，请参阅 <doc:STM32BlinkGuide>。

## 安装依赖

安装 [`stlink`](https://github.com/stlink-org/stlink) 命令行工具，例如使用 `brew install stlink`。

## 安装 Swift

安装本仓库 `.swift-version` 文件中指定的 Swift 工具链版本。推荐的方式是使用 [swiftly](https://www.swift.org/swiftly/)：

```shell
$ cd stm32-lvgl
$ swiftly install
```

使用所提供的脚本获取 LVGL 和 LLVM Embedded Toolchain for Arm 这两个依赖：

```shell
$ ./fetch-dependencies.sh
```

## 构建项目

构建固件：

```shell
$ make
```

## 在设备上运行

通过 ST-LINK USB 端口将 STM32F746G-DISCO 开发板连接到你的 Mac。烧录固件：

```shell
$ make flash
```

界面会在开发板的 LCD 显示屏上显示动画，并且触摸屏会对输入作出响应。

## 在模拟器中运行

无需硬件，在桌面 SDL 模拟器中构建并运行同一套界面代码：

```shell
$ make simulator
```

## 进一步了解链接器脚本

ELF 链接、链接器脚本和打包方案的详细说明都写在[链接器脚本](https://github.com/swiftlang/swift-embedded-examples/blob/main/stm32-lvgl/Sources/Support/linkerscript.ld)内部。

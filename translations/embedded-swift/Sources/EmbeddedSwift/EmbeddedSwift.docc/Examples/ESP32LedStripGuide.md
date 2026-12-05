# 在 ESP32 上驱动 WS2812 LED 灯带

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/esp32-led-strip-sdk", purpose: download, label: "Open on GitHub")
    @PageImage(purpose: card, source: "ESP32LedStripGuide-card", alt: "An ESP32-C6-DevKitC-1 board driving a lit WS2812 LED strip.")
}

使用 ESP-IDF SDK，在基于 RISC-V 的 ESP32 设备上运行一个驱动 WS2812 LED 灯带显示动画的 Swift 程序。

## 概述

本示例演示了如何使用 CMake 与 ESP-IDF SDK 集成，并结合现有的 LED 灯带库从 Swift 中控制 WS2812 灯珠。目标开发板是 ESP32-C6-DevKitC-1，它通过 SPI 从 GPIO 引脚 8 驱动灯带的数据引脚。任何基于 RISC-V 的 Espressif 芯片都可以使用。

<img src="https://github.com/swiftlang/swift-embedded-examples/assets/1186214/15f8a3e0-953e-426d-ad2d-3902baf859be">

Swift 代码将 ESP-IDF LED 灯带驱动封装在一个 `LedStrip` 结构体中，并由 `app_main` 入口点（ESP-IDF 应用程序的标准 C 入口点）在无限循环中让一个随机颜色的像素呈现动画效果：

```swift
@_cdecl("app_main")
func main() {
  print("Hello from Swift on ESP32-C6!")

  let n = 1
  let ledStrip = LedStrip(gpioPin: 8, maxLeds: n)
  ledStrip.clear()

  var colors: [LedStrip.Color] = .init(repeating: .off, count: n)
  while true {
    colors.removeLast()
    colors.insert(.lightRandom, at: 0)

    for index in 0..<n {
      ledStrip.setPixel(index: index, color: colors[index])
    }
    ledStrip.refresh()

    let blinkDelayMs: UInt32 = 500
    vTaskDelay(blinkDelayMs / (1000 / UInt32(configTICK_RATE_HZ)))
  }
}
```

## 安装 ESP-IDF

按照 [ESP-IDF“快速入门”指南](https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32c6/get-started/index.html)设置 [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/) 开发环境。

> Important: 请专门针对基于 RISC-V 的 Espressif 芯片配置你的环境。嵌入式 Swift 不支持基于 Xtensa 的产品。

在加入 Swift 之前，请先确认你的环境能够构建标准的 C/C++ 示例项目。一个不错的测试方法是构建并运行 ESP-IDF 中的 `get-started/blink` 示例。

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它应当报告“6.2-dev”或更新的开发快照。

## 构建项目

执行（source）ESP-IDF 环境脚本，使 `idf.py` 在你的 shell 中可用：

```shell
$ . <path-to-esp-idf>/export.sh
```

进入示例目录并设置目标开发板。支持任何基于 RISC-V 的 Espressif 芯片：

```shell
$ cd esp32-led-strip-sdk
$ idf.py set-target esp32c6  # or esp32c3, esp32p4, etc.
```

构建项目：

```shell
$ idf.py build
```

## 在设备上运行

用 USB 将 ESP32-C6-DevKitC-1 开发板连接到你的 Mac。接上一条外部 WS2812 LED 灯带，并使用 GPIO 引脚 8 作为数据引脚。你可能需要使用电平转换器。

烧录固件：

```shell
$ idf.py flash
```

LED 灯带会显示一串朝同一方向移动的随机颜色动画。

## 使用 Wokwi 进行模拟

如果你没有实体设备，可以直接在 VS Code 中模拟运行固件。具体步骤如下：

1. 按上文所示构建项目，生成固件二进制文件。
2. 安装 [Wokwi for VS Code](https://docs.wokwi.com/vscode/getting-started/) 扩展。
3. 在 VS Code 中打开 `diagram.json` 文件。
4. 点击 Play 按钮开始模拟。
5. 随时点击 Pause 按钮即可冻结模拟，并检查 GPIO 引脚的当前状态。

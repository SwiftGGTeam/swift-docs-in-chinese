# 与 Raspberry Pi Pico SDK 集成

搭建一个能无缝使用 Pico SDK 中 C API 的项目。

## 概述

[Raspberry Pi Pico 和 Pico W](https://www.raspberrypi.com/products/raspberry-pi-pico/) 的开发通常使用 [Pico SDK](https://github.com/raspberrypi/pico-sdk)，厂商还提供了若干[示例项目，位于 pico-examples 仓库中](https://github.com/raspberrypi/pico-examples)。SDK 和示例项目的配置方法见：

- [https://www.raspberrypi.com/documentation/microcontrollers/c_sdk.html#sdk-setup](https://www.raspberrypi.com/documentation/microcontrollers/c_sdk.html#sdk-setup)
- [https://datasheets.raspberrypi.com/pico/getting-started-with-pico.pdf](https://datasheets.raspberrypi.com/pico/getting-started-with-pico.pdf)

在尝试将 Swift 与 Pico SDK 一起使用之前，请确保你的环境工作正常，能够构建所提供的 C/C++ 示例项目。

下面将从零开始搭建一个只有三个文件的最小项目，以讲解其中的关键概念。如需一个支持多种 Pico 开发板、更完整充实的示例，请参阅 [rpi-pico-blink-sdk](https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico-blink-sdk) 项目。

## 使用桥接头文件配置 CMake

Pico SDK 使用 CMake 作为构建系统，因此与之集成最简单的方式，就是同样使用 CMake 在该 SDK 及其库的基础上构建 Swift 固件应用。下面以一个“blinky”示例（只是让板载 LED 闪烁的代码）来说明这种配置。

我们来创建一个目录，其中包含一个 Swift 源文件、一个桥接头文件和一个 CMake 定义文件：

```
./SwiftPicoBlinky/Main.swift
./SwiftPicoBlinky/BridgingHeader.h
./SwiftPicoBlinky/CMakeLists.txt
```

在 `Main.swift` 中，添加基本的逻辑：为 Pico 板载 LED 初始化 GPIO 端口，然后在循环中将其打开和关闭：

```swift
@main
struct Main {
  static func main() {
    let led = UInt32(PICO_DEFAULT_LED_PIN)
    gpio_init(led)
    gpio_set_dir(led, /*out*/true)
    while true {
      gpio_put(led, true)
      sleep_ms(250)
      gpio_put(led, false)
      sleep_ms(250)
    }
  }
}
```

注意，我们使用的是 Pico SDK 中用 C 定义的函数和变量。为此，Swift 编译器需要能够访问定义这些函数和变量的 C 头文件。最简洁的做法是定义一个模块映射，但为了简单起见，我们直接使用桥接头文件，让这些声明无需模块即可在 Swift 中可见。`BridgingHeader.h` 应包含：

```c
#pragma once

#include "pico/stdlib.h"
```

最后，我们需要在 CMake 中定义应用的构建规则，这些规则会用到 Pico SDK 中的 CMake 逻辑。下面的 `CMakeLists.txt` 内容利用了 CMake 3.29 对 Swift 语言的原生支持：

```cmake
cmake_minimum_required(VERSION 3.29)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(swift-blinky)
pico_sdk_init()

# Enable Swift language support
enable_language(Swift)

# Set Swift compilation mode to whole module optimization
set(CMAKE_Swift_COMPILATION_MODE wholemodule)

add_executable(swift-blinky Main.swift)
set_target_properties(swift-blinky PROPERTIES 
  LINKER_LANGUAGE CXX)

target_compile_options(swift-blinky PUBLIC "$<$<COMPILE_LANGUAGE:Swift>:SHELL:
  -enable-experimental-feature Embedded
  -target armv6m-none-none-eabi -Xcc -mfloat-abi=soft -Xcc -fshort-enums
  -Xfrontend -function-sections
  -import-bridging-header ${CMAKE_CURRENT_LIST_DIR}/BridgingHeader.h
>")

target_link_libraries(swift-blinky
  pico_stdlib hardware_uart hardware_gpio
)

pico_add_extra_outputs(swift-blinky)
```

## 配置与构建

有了这三个文件，我们现在就可以为 Pico 配置并构建 Swift 固件了：

```bash
$ export PICO_BOARD=pico
$ export PICO_SDK_PATH=<path_to_pico_sdk>
$ export PICO_TOOLCHAIN_PATH=<path_to_arm_toolchain>
$ ls -al
-rw-r--r--   1 kuba  staff    39B Feb  2 22:08 BridgingHeader.h
-rw-r--r--   1 kuba  staff   650B Feb  2 22:08 CMakeLists.txt
-rw-r--r--   1 kuba  staff   262B Feb  2 22:08 Main.swift
$ mkdir build
$ cd build
$ cmake -S ../ -B . -G Ninja
$ ninja -v
```

这会在 `build/` 子目录中生成若干构建产物，其中包括 `swift-blinky.uf2`。在 BOOTSEL 模式下通过 USB 插入设备时，设备会呈现一个模拟的大容量存储卷，把这个文件复制进去，就可以直接上传到 Pico。

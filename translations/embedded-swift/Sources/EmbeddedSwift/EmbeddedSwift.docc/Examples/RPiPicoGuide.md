# 使用 Pico SDK 让 Raspberry Pi Pico 上的 LED 闪烁

@Metadata {
    @PageImage(purpose: card, source: "RPiPicoGuide-card", alt: "A Raspberry Pi Pico board.")
}

以 Raspberry Pi Pico 为目标嵌入式设备，在其上运行一个简单的 Swift 程序。

## 概述

在本指南中，我们将以 Raspberry Pi Pico 作为运行 Swift 应用程序的嵌入式设备。如果你手头没有实物也不用担心！你仍然可以在在线模拟器中运行这个应用程序。

## 安装 Swift

要安装用于嵌入式开发的 Swift，请按照 <doc:InstallEmbeddedSwift> 中的说明操作，它会指导你使用 `swiftly` 安装支持嵌入式 Swift 的最新开发快照。

要测试 Swift 是否已安装，请在 shell 或终端应用中运行 `swift --version`。输出中应当包含“6.2-dev”或类似内容，这表明你安装的是“开发快照”工具链。

## 安装嵌入式开发所需的依赖

按照[《Getting Started With Pico》指南](https://datasheets.raspberrypi.com/pico/getting-started-with-pico.pdf)（特别是附录 C 中的“Manually Configure your environment”一节）安装 Raspberry Pi Pico SDK 和 Arm 嵌入式工具链。根据你的环境和硬件导出以下三个环境变量：

```shell
$ export PICO_BOARD=pico
$ export PICO_SDK_PATH=...       # location to your Pico SDK
$ export PICO_TOOLCHAIN_PATH=... # location to the Arm Embedded Toolchain
```

如果你使用的是支持 Wi-Fi 的 Pico W / Pico 2W 开发板，而不是普通的 Pico，请注意你需要一套略有不同的设置，具体见 [Pico W 示例项目](https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-picow-blink-sdk)，仅仅指定 `PICO_BOARD=pico_w` 是行不通的。

安装 [CMake 3.29](https://cmake.org/) 或更高版本。

要测试是否已安装所有必需的组件，你可以在终端中运行以下命令：

```shell
$ swift --version
Apple Swift version 6.2-dev (LLVM 81ab6d9f7e4810f, Swift 9cc1947527bacea)
$ cmake --version
cmake version 3.29.2
$ echo $PICO_BOARD
pico
$ ls $PICO_SDK_PATH
CMakeLists.txt          README.md               external/               pico_sdk_version.cmake  tools/
CONTRIBUTING.md         cmake/                  lib/                    src/
LICENSE.TXT             docs/                   pico_sdk_init.cmake     test/
$ ls $PICO_TOOLCHAIN_PATH
13.2.Rel1-darwin-arm64-arm-none-eabi-manifest.txt  include/                                           share/
arm-none-eabi/                                     lib/
bin/                                               libexec/
```

## 构建一个“闪灯”嵌入式应用

嵌入式开发中的标准“Hello, World”就是一个让 LED 反复闪烁的程序。我们来构建一个。在 [swift-embedded-examples](https://github.com/swiftlang/swift-embedded-examples/blob/main/rpi-pico-blink-sdk/README.md) 中可以找到一套更完善、支持所有 Pico 开发板的设置，不过下面我们要展示的是，你只需要三个小文件就够了。我们先创建一个新的空目录，并为一个可以在 Pico SDK 之上使用的、基于 CMake 的项目准备一个简单的结构：

```
embedded-swift-tutorial
├── BridgingHeader.h
├── CMakeLists.txt
└── Main.swift
```

Main.swift 和 BridgingHeader.h 文件最初可以包含以下基本内容：

```swift
// Main.swift
let led = UInt32(PICO_DEFAULT_LED_PIN)
gpio_init(led)
gpio_set_dir(led, /*out*/true)
while true {
  gpio_put(led, true)
  sleep_ms(250)
  gpio_put(led, false)
  sleep_ms(250)
}
```

```c
// BridgingHeader.h
#include "pico/stdlib.h"
```

为了在 Pico SDK 的 CMake 支持之上进行构建，我们需要在 CMakeLists.txt 文件中添加一些额外的 CMake 逻辑：

```cmake
# CMakeLists.txt
cmake_minimum_required(VERSION 3.29)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

set(CMAKE_Swift_COMPILATION_MODE wholemodule)
set(CMAKE_Swift_COMPILER_WORKS YES)

project(blinky)
pico_sdk_init()
enable_language(Swift)

add_executable(blinky Main.swift)
set_target_properties(blinky PROPERTIES LINKER_LANGUAGE CXX)

# Clear the default COMPILE_OPTIONS which include C specific compiler flags that the Swift compiler will not accept
# Instead, set those options to only apply when compiling C code.
set_target_properties(pico_standard_link PROPERTIES INTERFACE_COMPILE_OPTIONS "")
target_compile_options(pico_standard_link INTERFACE "$<$<COMPILE_LANGUAGE:C>:SHELL: -ffunction-sections -fdata-sections>")

set(SWIFT_INCLUDES)
foreach(dir ${CMAKE_C_IMPLICIT_INCLUDE_DIRECTORIES})
    string(CONCAT SWIFT_INCLUDES ${SWIFT_INCLUDES} "-Xcc ")
    string(CONCAT SWIFT_INCLUDES ${SWIFT_INCLUDES} "-I${dir} ")
endforeach()

target_compile_options(blinky PUBLIC "$<$<COMPILE_LANGUAGE:Swift>:SHELL:
        -enable-experimental-feature Embedded
        -target armv6m-none-none-eabi -Xcc -mfloat-abi=soft -Xcc -fshort-enums -Xfrontend -function-sections
        -import-bridging-header ${CMAKE_CURRENT_LIST_DIR}/BridgingHeader.h
        ${SWIFT_INCLUDES}
        $<LIST:JOIN,$<LIST:TRANSFORM,$<TARGET_PROPERTY:blinky,COMPILE_DEFINITIONS>,PREPEND,-Xcc -D>, >
    >")

target_link_libraries(blinky pico_stdlib hardware_uart hardware_gpio)
pico_add_extra_outputs(blinky)
```

现在我们已经准备好为 Pico 配置并构建这个固件了。运行以下命令：

```shell
$ cmake -B build -G Ninja .    # configure step
$ cmake --build build          # build step
```

构建应当会成功，并生成多种格式（ELF、HEX、UF2）的固件，还包括一些信息转储文件（DIS、ELF.MAP）：

```shell
$ ls -al build/blinky*
-rwxr-xr-x  1 kuba  staff   8.0K Jan  1 12:00 build/blinky.bin*
-rw-r--r--  1 kuba  staff   145K Jan  1 12:00 build/blinky.dis
-rwxr-xr-x  1 kuba  staff    30K Jan  1 12:00 build/blinky.elf*
-rw-r--r--  1 kuba  staff   222K Jan  1 12:00 build/blinky.elf.map
-rw-r--r--  1 kuba  staff    23K Jan  1 12:00 build/blinky.hex
-rw-r--r--  1 kuba  staff    16K Jan  1 12:00 build/blinky.uf2
```

## 在设备上运行固件

如果你有一块 Raspberry Pi Pico，现在我们就来上传构建好的固件并运行它。如果你没有，请跳到下一节，**改为在模拟器中**运行完全相同的固件文件。

用 USB 线将 Raspberry Pi Pico 开发板连接到你的 Mac，并确保它处于 USB 大容量存储固件上传模式。如果你还从未上传过任何固件，通常就处于这种模式——如果 Pico 的存储器中不包含任何有效固件，它就会启动到固件上传模式。一旦上传了有效的固件，设备在插入后就会运行该固件。要回到固件上传模式，*请在插入开发板的同时按住 BOOTSEL 按钮*。

随后 Pico 应当会以已挂载卷的形式出现在 /Volumes 中（此处名为 RPI-RP2）：

```shell
$ ls -al /Volumes
lrwxr-xr-x   1 root  wheel     1B Jan  1 12:00 Macintosh HD@ -> /
drwx------   1 kuba  staff    16K Dec 31  1969 RPI-RP2/
```

将 UF2 文件复制到这个卷中：

```shell
$ cp build/blinky.uf2 /Volumes/RPI-RP2
```

这样 Pico 就会自动安装固件、重新启动并运行该固件。

绿色 LED 现在应当会反复闪烁。好极了！我们的第一个嵌入式 Swift 程序在嵌入式设备上运行起来了！

## 在模拟器中运行固件

如果你没有实体的 Pico，或者想要快速迭代，可以使用 [Wokwi](https://wokwi.com/)，它是一个免费的在线模拟器，可以模拟包括 Raspberry Pi Pico 在内的多种嵌入式微控制器。它执行的固件二进制文件与你通常上传到实体设备上的完全相同，并且逐条指令地进行模拟。

打开一个 [Wokwi 中的新 Pico 项目](https://wokwi.com/projects/new/pi-pico)。点击编辑器面板，但不要编写 C 代码，而是按下 F1 并选择“Upload Firmware and Start Simulation”。然后选择我们的构建过程生成的 UF2 文件。

将 UF2 文件上传到 Wokwi 后，模拟就会开始，LED 应当会开始反复闪烁。好极了！我们的第一个嵌入式 Swift 程序在模拟器中运行起来了！

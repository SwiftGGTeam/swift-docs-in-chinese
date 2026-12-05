# 与嵌入式平台集成

了解将 Swift 与现有嵌入式系统集成的常见模式和方法。

## 概述

大多数嵌入式平台都提供由驱动、库和 HAL（硬件抽象层）组件构成的 SDK，它们通常用 C 语言编写。借助嵌入式 Swift 的 C 互操作性，你可以与这些现有 SDK 无缝集成。

这样就能直接在 Swift 中使用 SDK 的全部 API，而且这通常是最容易上手的方式——因为 SDK 的所有功能都可以直接在你的 Swift 代码中使用。此外，你还可以围绕 C SDK 构建 Swift 封装，以提供更符合 Swift 习惯的 API。这种方式需要多做一些工作，但可以得到更好用、类型更安全的接口，利用 Swift 强大的类型系统和安全特性，防止在与底层硬件交互时出现常见错误。

另外，对于资源最受限的环境，或者在你需要完全掌控硬件的时候，可以不依赖任何 SDK 来开发裸机 Swift 应用。这种方式需要你直接用 Swift 实现自己的硬件初始化代码和外设驱动，或者用 C 实现并辅以 Swift 封装。裸机开发能给你最大的灵活性，但需要对目标硬件有更深入的了解。

## 常见的集成模式

### 使用桥接头文件

与嵌入式平台 SDK 集成最简单的方法，是使用一个导入所需 C 头文件的桥接头文件：

```c
// BridgingHeader.h
#include "platform_specific_header.h"
#include "hardware_drivers.h"
```

编译 Swift 代码时，引入这个头文件：

```bash
swiftc -enable-experimental-feature Embedded -wmo \
  -import-bridging-header BridgingHeader.h \
  -target <target-triple> \
  YourSwiftCode.swift -c -o output.o
```

在构建一整套 Swift 库时，不建议使用桥接头文件；但如果目标只是在现有软件生态中加入单个 Swift 模块，这是一种非常简单的方法。

### 与构建系统集成

大多数嵌入式平台使用以下构建系统之一：

1. **CMake**。
2. **Make**。
3. **平台专用的构建工具**——它们通常允许集成自定义构建步骤。

对于 (1) 和 (2)，本文档将来会添加相应的文章。对于 (3)，总是可以手动调用 Swift 编译器（`swiftc`）并传入正确的标志，生成可在构建系统中进一步使用的 .o 文件。详情请参阅 <doc:Basics> 一文。

### 匹配平台的 ISA 和 ABI

将 Swift 代码与嵌入式平台集成时，正确匹配目标系统的指令集架构（ISA）和应用二进制接口（ABI）至关重要。Swift 编译器需要特定的参数，才能生成与目标微控制器的架构和调用约定兼容的代码。这些设置不匹配可能会导致难以调试的问题，甚至完全无法执行。

不同的微控制器需要特定的目标三元组和编译器标志，才能生成合适的机器码。以下是你会用到的常见配置：

- **ARM Cortex-M0/M0+**：`-target armv6m-none-none-eabi`——用于低功耗、精简的 ARM 内核
- **ARM Cortex-M3/M4**：`-target armv7m-none-none-eabi`——用于性能更强的 32 位 ARM 内核
- **ARM Cortex-M4F**（带 FPU）：`-target armv7em-none-none-eabi -Xcc -mfloat-abi=hard -Xcc -mfpu=fpv4-sp-d16`——用于带硬件浮点的内核
- **RISC-V**：`-target riscv32-none-none-elf`——用于基于 RISC-V 的微控制器

其他需要考虑的重要编译器标志包括：
- `-Xcc -mfloat-abi=[soft|hard]`——决定浮点参数是通过整数寄存器（soft）还是浮点寄存器（hard）传递
- `-Xcc -fshort-enums`——让枚举使用尽可能小的整数类型，这对与 C 代码的 ABI 兼容性很重要
- `-Xcc -mcpu=specific-cpu`——指定确切的 CPU 型号，以生成优化程度更高的代码
- `-Xfrontend -function-sections`——将每个函数放在各自的段中，以便在链接时更好地消除死代码（对于 ELF 目标，推荐使用这项设置）

## 平台示例

### Raspberry Pi Pico

关于与 Raspberry Pi Pico SDK 集成的详细说明，请参阅 <doc:IntegrateWithPico>。

### ESP32

注意，嵌入式 Swift 只支持基于 RISC-V 架构的芯片（例如 ESP32-C3、ESP32-C6、ESP32-P4）。不支持 Xtensa ISA（例如用于 ESP8266 或 ESP32-S2 和 ESP32-S3）。

对于使用 ESP-IDF 框架的 ESP 微控制器，本文档将来会添加相应的文章。

### STM32

可以通过两种方式用嵌入式 Swift 为 STM32 微控制器编程：

1. 使用 STM32Cube HAL/LL 库——这需要与 STM32Cube 构建系统正确集成
2. 裸机方式——详情请参阅 <doc:STM32BaremetalGuide>

### Zephyr

关于如何将嵌入式 Swift 与 Zephyr 集成的详细文档，请参阅 <doc:IntegrateWithZephyr>。

### 裸机开发

对于完全不使用任何 SDK 的裸机开发，请参阅 <doc:Baremetal>，了解如何实现所需的启动代码和硬件初始化。

## 提示与技巧

- 在 Swift 代码中使用 `print()` 会产生对 `putchar` 的依赖，该函数必须由你的平台提供。如果你打算使用 Swift 的打印功能，请确保你的嵌入式环境中有这个 C 标准库函数可用。

- 为了便于调试，可以考虑实现一个名为 `putchar` 的 C 函数，作为自定义的打印处理程序，将输出重定向到你的调试通道（UART、SWO、RTT 等）。许多嵌入式平台默认已经这样做了。

- 在开发期间使用 `-g` 编译器标志来包含调试信息，这样更容易用 GDB 或 OpenOCD 等调试器追踪问题。

- 使用优化标志来控制代码体积和性能：
  - 在开发期间使用 `-Onone`，以加快编译速度并获得更好的调试体验
  - 在发布构建中使用 `-O` 或 `-Osize`，以尽量减小代码体积并最大化性能
  - 对于内存极度受限的环境，尤其可以考虑 `-Osize`

- 如果你不能使用 `-Onone`（例如，因为生成的二进制文件大小超出了平台限制），但仍希望尽可能便于调试，请使用 `-assert-config=Debug` 标志。它会启用断言，并在失败时输出额外的调试信息。

请记住，嵌入式 Swift 的设计目标是尽量减少对整体系统架构的影响，让你可以从小的 Swift 组件开始，随着你在嵌入式环境中对这门语言越来越熟悉，再逐步扩大 Swift 代码库。

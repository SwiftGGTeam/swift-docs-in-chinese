# 使用嵌入式 Swift 搭建裸机 STM32 项目

直接使用底层 Swift 代码为 STM32 微控制器编程。

## 概述

本教程将指导你使用嵌入式 Swift 搭建一个裸机 STM32 项目，创建一个简单的 LED 闪烁应用程序，并通过 UART 输出文本，这就是嵌入式系统中的“Hello World”。具体来说，我们将使用 STM32F746G-DISCO（探索板）开发板，但这套设置（只需稍作调整）也适用于大多数其他 STM32 设备。

我们将从零开始编写一个完整的固件，包括底层启动代码、直接配置硬件寄存器、自定义链接器脚本等等。除了用于学习目的之外，这种程度的控制通常只有在特殊的场景下才需要，因为它涉及更多的工作和更高的复杂度。如果你想要一条更简单的入门路径，可以改为与现有的嵌入式 SDK（例如 STCube 或 BSP）集成，它们提供了更高层的 API 和硬件抽象。关于常见集成模式的指导，请参阅 <doc:IntegratingWithPlatforms>。

## 总体计划

整个裸机项目将包括：
- 一个描述项目整体结构的 Package.swift 文件
- 由 Swift MMIO 生成的 GPIO 寄存器定义
- 一个定义编译和链接标志的 toolset.json 文件
- 一个用作构建和烧录简单快捷方式的 Makefile
- 一个简单的链接器脚本
- 一个中断向量表，以及一个实现基本启动代码的复位函数
- 最后，是用嵌入式 Swift 编写的应用程序逻辑，它会设置 UART 并打印“Hello World”

我们开始吧！

## 前提条件

- Mac 或 Linux
- 通过 USB 线连接的 STM32F746G-DISCO 开发板
- 使用 swiftly 安装的 Swift 工具链

## 第 1 步：创建新的 Swift 包

为你的项目创建一个新目录，并初始化一个 Swift 包：

```bash
mkdir STM32BlinkLED
cd STM32BlinkLED
swift package init --type executable
```

由此生成的初始 Swift 代码位于 `Sources/STM32BlinkLED/STM32BlinkLED.swift` 中，目前我们可以保留其现有内容：

```swift
// The Swift Programming Language
// https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/

@main
struct STM32BlinkLED {
    static func main() {
        print("Hello, world!")
    }
}
```

我们来让这个 print 真正工作起来，把文本输出到 UART。

## 第 2 步：下载 Arm Toolchain for Embedded

我们将使用 [Arm Toolchain for Embedded](https://github.com/arm/arm-toolchain/tree/arm-software/arm-software/embedded)（以前称为“LLVM Toolchain for ARM”）来提供基本的 C 层辅助代码，具体来说就是 memset、memcpy 和一个内存分配器（malloc、free）。

前往 [https://github.com/arm/arm-toolchain/releases](https://github.com/arm/arm-toolchain/releases)，下载适用于你的主机操作系统的最新发布版“ATfe”：
- 在 macOS 上，可以下载例如 `ATfE-20.1.0-Darwin-universal.dmg`。
- 在 x86_64 Linux 上，可以下载例如 `ATfE-20.1.0-Linux-x86_64.tar.xz`。

展开工具链，并将其内容复制到我们项目的 `llvm-toolchain` 子目录中。最终我们应当得到如下结构：
```shell
STM32BlinkLED
|- llvm-toolchain
   |- bin/
   |- CHANGELOG.md
   |- docs/
   |- include/
   |- lib/
   |- README.md
   |- ...
|- Sources
|- Package.swift
```

## 第 3 步：配置包

编辑 `Package.swift` 文件，为嵌入式开发配置你的项目。具体来说，我们要将 Swift MMIO 用作依赖，并创建两个辅助 target：“Registers”和“Support”：

```swift
// swift-tools-version: 5.10
import PackageDescription

let package = Package(
  name: "STM32BlinkLED",
  platforms: [.macOS(.v11)],
  products: [
    .executable(name: "STM32BlinkLED", targets: ["STM32BlinkLED"])
  ],
  dependencies: [
    .package(url: "https://github.com/apple/swift-mmio", branch: "main"),
  ],
  targets: [
    .executableTarget(
      name: "STM32BlinkLED",
      dependencies: ["Registers", "Support"]),
    .target(
      name: "Registers",
      dependencies: [.product(name: "MMIO", package: "swift-mmio")]),
    .target(
      name: "Support"),
  ])
```

然后为这两个新 target 创建各自的源代码目录（暂时为空）：

```shell
$ mkdir Sources/Registers
$ mkdir Sources/Support
$ mkdir Sources/Support/include
```

## 第 4 步：使用 SVD2Swift 生成 MMIO 寄存器描述

SVD2Swift 是 Swift MMIO 提供的一个工具，可以根据 SVD（System View Description，系统视图描述）文件自动生成 Swift 代码。SVD 文件包含微控制器中所有内存映射寄存器的详细描述，因此对于嵌入式开发来说非常宝贵。使用生成的这些代码，我们就能以类型安全的方式访问 STM32F7 微控制器的硬件寄存器。

首先，我们要从作为依赖添加的 swift-mmio 包中构建 SVD2Swift 工具，然后下载适用于我们这款微控制器的 SVD 文件，最后生成我们所需的寄存器定义：

```shell
$ swift build --product SVD2Swift
$ curl -L "https://github.com/swiftlang/swift-embedded-examples/raw/refs/heads/main/Tools/SVDs/stm32f7x6.patched.svd" -O
$ .build/debug/SVD2Swift --input stm32f7x6.patched.svd --output Sources/Registers --access-level public \
  --peripherals RCC USART1 GPIOA GPIOB GPIOC GPIOD GPIOE GPIOF GPIOG GPIOH GPIOI GPIOJ GPIOK
```

Tip: 如果构建因任何原因失败，通常可以给 `swift build` 加上 `--verbose` 标志，查看构建系统运行的完整命令列表。

## 第 5 步：创建 toolset.json 文件

在项目目录中创建一个 `toolset.json` 文件，为基于 ARMv7 的 STM32 微控制器配置构建所需的基本设置。这个文件定义了 Swift 编译器、C 编译器和链接器的选项：

```json
{
  "schemaVersion": "1.0",
  "swiftCompiler": {
    "extraCLIOptions": [
      "-enable-experimental-feature", "Embedded",
    ]
  }
}
```

完成这一步后，我们来尝试用 `swift build` 进行构建。我们需要指定工具集文件的路径，以及正确的目标三元组：

```shell
$ swift build --configuration release --triple armv7em-none-none-eabi --toolset toolset.json
```

目前，编译阶段应当会成功，但链接会失败（因为我们还没有为嵌入式用途定义有效的链接器脚本）：

```shell
$ swift build --configuration release --triple armv7em-none-none-eabi --toolset toolset.json
...
error: link command failed with exit code 1 (use -v to see invocation)
ld.lld: error: unable to find library -lc
ld.lld: error: unable to find library -lm
ld.lld: error: libclang_rt.builtins.a: No such file or directory
clang: error: ld.lld command failed with exit code 1 (use -v to see invocation)
```

## 第 6 步：创建链接器脚本和启动代码

现在我们来创建链接器脚本、中断向量表和启动代码。

在项目根目录中创建一个名为 `stm32f4.ld` 的链接器脚本文件：

```
MEMORY
{
   flash (rx)      : ORIGIN = 0x08000000, LENGTH = 1024K  /* end: 0x08100000 */
   sram_stack (rw) : ORIGIN = 0x20000000, LENGTH = 32K    /* end: 0x20008000 */
   sram_data (rw)  : ORIGIN = 0x20008000, LENGTH = 160K   /* end: 0x20030000 */
   sram_heap (rw)  : ORIGIN = 0x20030000, LENGTH = 128K   /* end: 0x20050000 */
}

SECTIONS
{
  .text     : { *(.vectors*) ; *(.text*) } > flash
  .rodata   : { *(.rodata*) ; *(.got*) } > flash

  __flash_data_start = (. + 3) & ~ 3; /* 4-byte aligned end of text is where data is going to be placed (by elf2hex) */

  .bss      : { *(.bss*) } > sram_data
  .tbss      : { *(.tbss*) } > sram_data
  .data     : { *(.data*) } > sram_data

  __flash_data_len   = . - ORIGIN(sram_data);

  /DISCARD/ : { *(.swift_modhash*) }
  /* ARM metadata sections */
  /DISCARD/ : { *(.ARM.attributes*) *(.ARM.exidx) }
  /* ELF metadata sections */
  .symtab   : { *(.symtab) }
  .strtab   : { *(.strtab) }
  .shstrtab : { *(.shstrtab) }
  .debug    : { *(.debug*) }
  .comment  : { *(.comment) }
}

__stack_start      = ORIGIN(sram_stack);
__stack_end        = ORIGIN(sram_stack) + LENGTH(sram_stack);

__data_start      = ORIGIN(sram_data);
__data_end        = ORIGIN(sram_data) + LENGTH(sram_data);

__heap_start      = ORIGIN(sram_heap);
__heap_end        = ORIGIN(sram_heap) + LENGTH(sram_heap);
```

在 `Sources/Support/Startup.c` 中用 C 编写启动代码，定义中断表和复位处理程序：

```c
#include <stddef.h>
#include <stdint.h>

void enable_fpu(void) {
  *(volatile uint32_t *)0xE000ED88 |= (0xF << 20); // set CP10 and CP11 Full Access
}

// Reset entrypoint
__attribute__((naked)) __attribute__((noreturn)) void ResetISR(void) {
  asm volatile("bl    enable_fpu");
  asm volatile("ldr   r0, =__data_start // dst");
  asm volatile("ldr   r1, =__flash_data_start // src");
  asm volatile("ldr   r2, =__flash_data_len // size");
  asm volatile("bl    memcpy"); // Relocate data section to RAM
  asm volatile("bl    main");

  // If main returns, spin.
  asm volatile("b     .");
}

void IntDefaultHandlerISR() { __builtin_trap(); }

// These are provided by the linker script
extern void *__stack_start;
extern void *__stack_end;

// Primary interrupt vector table
__attribute__((section(".vectors"))) const void *Vectors[120] = {
    (void *)(((uintptr_t)&__stack_end) - 4), // initial SP
    ResetISR,                                //  1 0x04 The reset handler
    IntDefaultHandlerISR,                    //  2 0x08 The NMI handler
    // All other interrupts are not handled
};

// ELF entrypoint, not actually called at runtime, but it's a GC root
void *_start_elf(void) { return (void *)&Vectors; }
```

最后，我们来更新 `toolset.json`，为我们的嵌入式目标配置链接器设置。我们需要添加几个重要的选项：
1. 用 `-T` 标志指定我们的自定义链接器脚本
2. 指向我们下载的 ARM 工具链的库路径
3. 链接标准 C 库和运行时库
4. 禁用不适用于裸机代码的标准库和栈保护功能。

```json
{
  "schemaVersion": "1.0",
  "swiftCompiler": {
    "extraCLIOptions": [
      "-enable-experimental-feature", "Embedded",
      "-Xfrontend", "-disable-stack-protector",
      "-Xclang-linker", "-nostdlib",
    ]
  },
  "linker": {
    "extraCLIOptions": [
      "-T", "stm32f4.ld",
      "-e", "_start_elf",
      "-Lllvm-toolchain/lib/clang-runtimes/arm-none-eabi/armv7m_soft_fpv4_sp_d16_exn_rtti/lib",
      "-lc",
      "-lclang_rt.builtins",
    ]
  }
}
```

此时，链接*几乎*会成功，唯一未解析的引用应当是 stdout/putchar：

```shell
$ swift build --configuration release --triple armv7em-none-none-eabi --toolset toolset.json
ld.lld: error: undefined symbol: stdout
>>> referenced by putchar.c
>>>               libc_tinystdio_putchar.c.o:(putchar) in archive llvm-toolchain/lib/clang-runtimes/arm-none-eabi/armv7m_soft_fpv4_sp_d16_exn_rtti/lib/libc.a
```

我们并不打算真的提供 `stdout` 符号，而是提供我们自己的自定义 `putchar`，将输出路由到 UART。

## 第 7 步：添加 UART 代码

在 `Sources/STM32BlinkLED/UART.swift` 新建一个文件：

```swift
import Registers

extension STM32BlinkLED {
  static func initUartOutput() {
    // A9 is UART1 TX, which is relayed by ST-LINK over USB

    // Clock configuration
    rcc.ahb1enr.modify { $0.raw.gpioaen = 1 }  // Enable AHB clock to port A
    rcc.apb2enr.modify { $0.raw.usart1en = 1 }  // Enable APB clock to usart 1

    // Configure A9 as UART1 TX
    gpioa.moder.modify { $0.raw.moder9 = 0b10 }  // Put Pin A9 into alternate function mode
    gpioa.otyper.modify { $0.raw.ot9 = 0b0 }  // Put Pin A9 into push pull
    gpioa.ospeedr.modify { $0.raw.ospeedr9 = 0b00 }  // Put Pin A9 into low speed
    gpioa.pupdr.modify { $0.raw.pupdr9 = 0b00 }  // Disable pull up/down on Pin A9
    gpioa.afrh.modify { $0.raw.afrh9 = 0b0111 }  // Set alternate function usart1 on Pin A9

    // Configure UART1, set the baud rate to 115200 (we boot at 16 MHz)
    usart1.brr.modify { $0.raw.storage = 16_000_000 / 115_200 }

    usart1.cr1.modify {
      $0.raw.ue = 1  // Enable USART 1
      $0.raw.te = 1  // Enable TX
    }
  }
}

func waitTxBufferEmpty() {
  // Spin while tx buffer not empty
  while usart1.isr.read().raw.txe == 0 {}
}

func tx(value: UInt8) {
  usart1.tdr.write { $0.raw.tdr_field = UInt32(value) }
}

@_cdecl("putchar")
public func putchar(_ value: CInt) -> CInt {
  waitTxBufferEmpty()
  tx(value: UInt8(value))
  waitTxBufferEmpty()
  return 0
}
```

## 第 8 步：打包并启动固件

现在固件应当可以成功构建，我们终于可以启动固件了！我们将使用 `elf2hex` 脚本把 `swift build` 生成的 ELF 文件转换成适合烧录的格式，然后使用开源 stlink 包中的 `st-flash` 工具来实际运行固件。我们还将使用 `minicom` 程序通过 UART 接收文本，UART 在主机系统上会以串口（也称为“COM 端口”）的形式呈现。

首先，确保我们已经安装了 st-link 和 minicom：
```shell
$ brew install stlink
$ st-info --probe
... TODO
$ brew install minicom
$ minicom --version
minicom version 2.10 (compiled Feb 22 2025)
Copyright (C) Miquel van Smoorenburg.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version
2 of the License, or (at your option) any later version.
```

然后获取 elf2hex 工具：

```shell
$ curl -L "https://raw.githubusercontent.com/swiftlang/swift-embedded-examples/refs/heads/main/Tools/elf2hex.py" -O
$ chmod +x elf2hex.py
```

接下来，构建、打包并烧录固件：

```shell
$ swift build --configuration release --triple armv7em-none-none-eabi --toolset toolset.json
$ ./elf2hex.py .build/release/STM32BlinkLED .build/release/STM32BlinkLED.hex
```

```shell
$ ls -al .build/release/STM32BlinkLED.hex
-rw-r--r--  1 kuba  staff    13K May 18 10:12 .build/release/STM32BlinkLED.hex
$ st-flash --connect-under-reset --format ihex write .build/release/STM32BlinkLED.hex
... TODO
```

烧录应当会成功，固件也会运行，但此时你还看不到任何 UART 输出，这是意料之中的。虽然我们已经创建了初始化 UART 和传输数据的函数，但还没有在主应用程序中真正调用初始化例程。LED 也不会闪烁，因为我们还没有为它配置 GPIO 引脚。在下一步中，我们将更新主应用程序文件，调用 UART 初始化函数并正确配置 LED 引脚。

## 第 9 步：为 UART 和 LED 配置引脚

现在我们来更新主应用程序文件，让它真正用上我们的 UART 设置并让 LED 闪烁。打开 `Sources/STM32BlinkLED/STM32BlinkLED.swift` 文件，并将其内容替换为：

```swift
import Registers

@main
struct STM32BlinkLED {
    static func main() {
        // Initialize UART for output
        initUartOutput()

        // Initialize LED (Pin I1 on STM32F746G-DISCO)
        let ledPin: UInt32 = 1

        // Enable clock for GPIO port I
        rcc.ahb1enr.modify { $0.raw.gpioien = 1 }

        // Configure I1 as output
        gpioi.moder.modify { $0.raw.moder1 = 0b01 } // Output mode
        gpioi.otyper.modify { $0.raw.ot1 = 0b0 }    // Push-pull mode
        gpioi.ospeedr.modify { $0.raw.ospeedr1 = 0b00 } // Low speed

        print("Hello from Embedded Swift on STM32F7!")

        // Main loop - toggle LED and print message
        var count = 0
        while true {
            // Toggle the LED
            let ledState = count % 2 == 0
            gpioi.bsrr.write {
                if ledState {
                    $0.raw.bs1 = 1  // Set pin (LED on)
                } else {
                    $0.raw.br1 = 1  // Reset pin (LED off)
                }
            }

            // Print status message every iteration
            print("LED is now \(ledState ? "ON" : "OFF") - count: \(count)")

            // Delay using a simple counter
            for _ in 0..<500_000 {
                // Empty loop to create delay
                // This is not accurate timing, just a busy-wait
            }

            count += 1
        }
    }
}
```

现在我们需要创建一个 Makefile 来简化构建和烧录过程。在项目根目录中创建一个名为 `Makefile` 的文件：

```makefile
.PHONY: build flash clean

# Serial port for UART output viewing (change to match your system)
SERIAL_PORT ?= /dev/tty.usbmodem14203

build:
 swift build --configuration release --triple armv7em-none-none-eabi --toolset toolset.json
 ./elf2hex.py .build/release/STM32BlinkLED .build/release/STM32BlinkLED.hex

flash: build
 st-flash --connect-under-reset --format ihex write .build/release/STM32BlinkLED.hex

monitor:
 minicom -D $(SERIAL_PORT) -b 115200

clean:
 swift package clean
 rm -f .build/release/STM32BlinkLED.hex
```

现在你只需一条命令就可以构建并烧录固件：

```shell
$ make flash
```

要查看 UART 输出，请确定你的 STM32F7 开发板在系统中显示为哪个串口。探索板上的 ST-Link 会将自己呈现为一个 USB 转串口设备。确定了正确的端口之后（如有需要，请更新 Makefile 中的 SERIAL_PORT 变量），运行：

```shell
$ make monitor
```

现在你应当能在 minicom 终端中看到“Hello from Embedded Swift on STM32F7!”，后面跟着 LED 状态消息，并且开发板上的 LED 应当正在闪烁。

## 总结

恭喜！你已经成功地使用嵌入式 Swift 以裸机模式搭建并编程了一个 STM32 微控制器。这个简单的 LED 闪烁项目展示了嵌入式编程的基本概念：

1. 设置硬件寄存器
2. 配置 GPIO 引脚
3. 创建延时函数
4. 实现主循环

在此基础上，你可以扩展这个项目，加入更复杂的功能，例如与传感器交互、实现通信协议或添加用户输入。

## 后续步骤

- 添加按钮输入来控制 LED 闪烁模式
- 用基于定时器的正规延时代替忙等待的方式
- 添加 UART 通信，将调试消息发送到你的计算机
- 探索 ADC、I2C 或 SPI 等其他外设

祝你用 Swift 进行嵌入式编程愉快！

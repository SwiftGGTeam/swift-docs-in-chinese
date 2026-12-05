# 在裸机模式下使用嵌入式 Swift

不借助 SDK 进行编程，以获得最大的控制权和最小的体积。

## 概述

以“裸机模式”开发，意味着直接针对硬件编程，不借助任何操作系统或 SDK 抽象。这能提供最大的控制权和最小的代码体积，但需要对硬件有更深入的了解。

嵌入式 Swift 支持真正的裸机开发，你可以通过操作内存映射寄存器来直接为硬件外设编程。这种方式适用于：

- 资源极度受限的环境
- 需要确定性行为的安全关键型应用
- 需要完全掌控硬件方方面面的项目
- 用于理解硬件与软件如何交互的教学目的

## 裸机项目的关键组成部分

一个完整的裸机项目通常包括：

1. **启动代码**——在 `main()` 运行之前设置初始环境
2. **中断向量表**——将硬件事件映射到处理函数
3. **链接器脚本**——定义内存布局和段
4. **硬件寄存器定义代码**——用于与外设交互
5. **运行时支持**——例如 `memcpy` 和 `malloc` 等函数的实现
6. **应用逻辑**——你实际的嵌入式应用代码

关于包含所有这些组成部分的完整可运行示例，请参阅 <doc:STM32BaremetalGuide>。本文档的其余部分提供在裸机模式下工作时通用的、与平台无关的指导。不过，裸机开发涉及的许多问题超出了本文档的范围，需要你对自己的具体环境有更深入的了解。这些信息通常由开发板厂商、MCU 规格说明、执行核心的 ISA 规格说明、C 工具链文档、ELF 文件格式规格说明以及其他类似来源提供。

## 硬件访问模式

### 1. 使用指针直接访问内存

注意，几乎在任何情况下，都不建议使用 UnsafePointer 直接访问已知地址上的寄存器，因为要正确做到这一点很棘手，这种方式本质上是不安全的（并且会把保证安全的责任转移给使用者），还很容易导致极难调试的运行时问题。不过，有时可能确实有必要使用这种方法。

直接访问硬件寄存器时的一个常见问题是，编译器可能会认为重复的读取或写入是多余的，从而将其优化掉。这是大多数编程语言（包括 C 和 C++）中指针固有的问题。

```swift
// Accessing a register at address 0x40010000
let gpioBase = 0x40010000

// ❌ Do not do this - the memory write might be optimized out
let gpioDataRegister = UnsafeMutablePointer<UInt32>(bitPattern: gpioBase)!
gpioDataRegister.pointee |= (1 << 5) // Set bit 5
```

硬件寄存器是易变的（volatile）——它们的值可能独立于程序的执行而发生变化（由于硬件事件、中断或外设操作）。为了确保行为正确，你必须告知编译器这些内存位置是易变的，以防止不必要的优化：

```swift
// Need to use these flags: -enable-experimental-feature Volatile
import _Volatile

// ✅ Use VolatileMappedRegister for volatile semantics
let gpioBase: UInt = 0x40010000
let gpioDataRegister = VolatileMappedRegister<UInt32>(unsafeBitPattern: gpioBase)
... = gpioDataRegister.load()
gpioDataRegister.store(1 << 5)
```

只要条件允许，请考虑使用 Swift MMIO（见下文）。它同样提供正确的易变语义，但更重要的是，它为单个寄存器及其字段提供了类型安全。

### 2. 使用 Swift MMIO 进行类型安全的寄存器访问

Swift MMIO 为内存映射硬件提供强类型访问，并且可以根据 SVD 文件自动生成寄存器定义。它能为硬件寄存器提供更高层、类型安全的访问方式，例如：

```swift
// Type-safe register access
gpioa.odr.write { $0.odr5 = true } // Set pin 5 high
```

详情请参阅 [Swift MMIO](https://github.com/apple/swift-mmio/)，使用它的引导式示例请参阅 <doc:STM32BaremetalGuide>。

## 创建链接器脚本与数据段重定位

裸机项目需要一个自定义的链接器脚本，才能将代码和数据正确地放置到内存中。要做好这件事相对复杂，你需要了解目标设备的内存映射、闪存和 RAM 配置，还需要了解 ELF 文件格式，以及你预计整个程序会用到哪些代码段和数据段。

除了定义代码在运行时的位置之外，链接器脚本还需要：
- 处理并协调“零填充”全局变量（即 BSS 段）的初始化
- 处理并协调非零可写全局变量的初始化（将初始值从闪存复制到 RAM）

下面是一个不完整的示例链接器脚本草图：

```
MEMORY
{
   flash (rx)  : ORIGIN = 0x08000000, LENGTH = 1024K
   sram (rwx)  : ORIGIN = 0x20000000, LENGTH = 320K
}

SECTIONS
{
  .text   : { *(.vectors*) ; *(.text*) } > flash
  .rodata : { *(.rodata*) ; *(.got*) } > flash
  .bss    : { *(.bss*) } > sram             ; needs runtime handling
  .data   : { *(.data*) } > sram AT>flash   ; needs runtime handling

  ...
}
```

与之对应的示例启动代码草图（用 C 编写）：

```c
void ResetISR(void) {
  // Initialize bss section
  uint8_t *bss = &__bss_start;
  while (bss < &__bss_end) *bss = 0;

  // Initialize read-write data section
  extern uint8_t __data_start_flash, __data_start, __data_end;
  uint8_t *src = &__data_start_flash;
  uint8_t *dst = &__data_start;
  while (dst < &__data_end) *dst++ = *src++;

  // Call main
  extern int main(void);
  main();

  // If main returns, loop forever
  while(1);
}
```

这两段代码都不能完整运行，它们只是用来展示链接器脚本和启动代码为了初始化全局变量需要完成的工作有多复杂。

Tip: 如果这部分处理不正确，典型的症状是全局变量“不起作用”，也就是说，从中读取得不到正确的值，向其写入的内容也无法保留。一个很好的复核方法是使用调试器，在运行时转储内存，并检查它是否与 ELF 文件的虚拟内存布局一致。

此外，项目经常是用从制造商网站、示例代码等处复制来的链接器脚本示例创建的。虽然这样起初往往能正常工作，但要特别注意像上面所示那样正确包含 .got 段。在 6.5 之前，即使是在嵌入式裸机环境中，Swift 也可能生成位置无关代码（PIC），而这种代码可能会用到全局偏移表（GOT）。如果生成了这类段，确保它们被包含在固件中、放置在正确的位置，并且链接器定义的符号考虑到了它们，这有助于在某些情况下避免隐蔽且难以复现的崩溃。

## 向量表与中断

向量表是一个关键组成部分，它将硬件中断和异常映射到代码中特定的处理函数。它通常位于闪存的起始位置，包含处理器在响应各种事件时使用的函数指针。

发生中断时，处理器会通过索引这张表自动跳转到相应的处理函数。如果你没有提供特定的处理函数，通常会让它指向一个有助于调试的默认处理函数。

向量表结构示例：

```c
// Vector table for ARM Cortex-M
__attribute__((section(".vectors"))) const void *VectorTable[] = {
  (void*)0x20008000,  // Initial stack pointer
  ResetISR,           // Reset handler
  DefaultHandler,     // NMI handler
  DefaultHandler,     // Hard fault handler
  // Additional vectors as needed
};
```

如果你想在 Swift 代码中真正处理某个中断（例如 GPIO 或 UART 中断），可以在 C 中前向声明该函数，并在 Swift 中用 `@cdecl` 定义它：

```c
// In startup.c or header file
void UART1_IRQHandler(void);
```

```swift
// In Swift code
@_cdecl("UART1_IRQHandler")
func uartInterruptHandler() {
    // Handle UART interrupt in Swift
    // Clear interrupt flags, process received data, etc.
}
```

不过请注意，Swift 目前并不为执行中断的代码提供任何形式的同步或“中断安全”。也就是说，如果你的中断处理函数修改了主程序也会访问的全局变量，你就需要留意数据竞争，并确保进行适当的同步（例如使用原子操作，或在临界区期间禁用中断）。此外，中断处理函数应当保持简短、快速，以免阻塞其他重要的系统事件。

## 构建最小项目

要使用 SwiftPM 构建嵌入式 Swift 裸机项目，你需要这样的配置：

- 在 Package.swift 中定义的主应用 target。
- 在 Package.swift 中定义的辅助 C 代码 target——它包含你的 C 启动代码、向量表，可能还有一个汇编文件。
- 调用 `swift build` 时传入 `--triple` 参数，指定目标 CPU 架构和输出目标文件的格式。
- 使用一个 `toolset.json` 文件，定义通用的 Swift 和 C 编译标志以及链接标志。例如，它会在编译 Swift 代码时启用嵌入式 Swift 模式，并让链接器使用正确的链接器脚本。

示例文件结构：

```
MyBaremetalProject/
├── Package.swift
├── toolset.json
├── Sources/
│   ├── MyApp/
│   │   └── main.swift
│   └── CStartup/
│       ├── startup.c
│       ├── linker.ld
│       └── include/
│           └── startup.h
└── README.md
```

示例 toolset.json 文件：

```json
{
  "schemaVersion": "1.0",
  "swiftCompiler": {
    "extraCLIOptions": [
      "-enable-experimental-feature", "Embedded",
      "-Xclang-linker", "-nostdlib",
    ]
  },
  "linker": {
    "extraCLIOptions": [
      "-T", "Sources/CStartup/linker.ld",
      "--gc-sections",
    ]
  }
}
```

示例 Package.swift 文件：

```swift
// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "MyBaremetalProject",
    products: [
        .executable(
            name: "MyBaremetalApp",
            targets: ["MyApp"]
        )
    ],
    targets: [
        .executableTarget(
            name: "MyApp",
            dependencies: ["CStartup"],
            swiftSettings: [
                .enableExperimentalFeature("Embedded")
            ]
        ),
        .target(
            name: "CStartup",
            publicHeadersPath: "include"
        )
    ]
)
```

示例编译调用：

```bash
swift build --triple armv7em-none-eabi --toolset toolset.json
```

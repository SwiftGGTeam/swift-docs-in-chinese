# 学习嵌入式 Swift 基础

了解在典型嵌入式项目中使用嵌入式 Swift 的基本信息。

## 使用嵌入式 Swift

在嵌入式开发板上，典型的配置、构建和运行流程包括：

1. 获取包含目标平台 C 编译器、头文件和库的 SDK
2. 将 C 源代码和 Swift 源代码构建为目标文件。
3. 链接所有库、C 目标文件和 Swift 目标文件。
4. 将链接好的固件后处理为可烧录的格式（UF2、BIN、HEX 或定制格式）
5. 通过 USB 线将可烧录的二进制文件上传到开发板：可以使用厂商提供的某种 JTAG/SWD 工具，也可以将其复制到开发板呈现的模拟 USB 大容量存储卷中，或者使用自定义的平台引导加载程序。
6. 重启开发板，观察固件的物理效果（LED 亮起）、通过 USB 输出的 UART 内容，或者设备是否出现在网络中，等等。

其中许多步骤超出了本文档的范围，因为它们与 Swift 无关，需要独立于嵌入式 Swift 的使用来配置和完成。关于这些内容，请参阅硬件厂商提供的文档。

本文档只关注上面列表中的第 (2) 步。重要的是，你要先在不引入 Swift 的情况下，熟悉为你的开发板开发固件的细节。即使你想构建完全由纯 Swift 编写的固件，仍然需要厂商提供的工具来进行链接、后处理、上传等工作。

## 使用嵌入式 Swift 构建代码

以嵌入式 Swift 模式构建一组 Swift 源文件的基本方法，就是向编译器提供以下内容：
1. 目标三元组
2. `-enable-experimental-feature Embedded` 标志
3. 构成输入模块的一组源文件：

```shell
$ swiftc -target <target triple> -enable-experimental-feature Embedded -wmo \
  input1.swift input2.swift ... -c -o output.o
```

在 macOS 上，通常都装有 Xcode，而它附带的工具链尚不支持嵌入式 Swift。除非你下载、安装并激活 swift.org 的工具链，否则会看到如下错误：

```shell
$ swiftc input1.swift -enable-experimental-feature Embedded -wmo
<unknown>:0: error: unable to load standard library for target 'arm64-apple-macosx15.0'
```

要解决这个问题，请使用 Swiftly 安装 Swift 每日构建版工具链。完整说明请参阅 <doc:InstallEmbeddedSwift> 中的指南。

## 为具体的嵌入式目标构建 Swift 固件

要构建 Swift 固件（暂且不考虑与 SDK、库以及其他已有 C 代码的集成），我们可以使用 `-target` 参数指定 CPU 架构。目标三元组还决定了输出的目标文件是 ELF 文件还是 Mach-O 文件。例如：

```bash
# To build an ARMv7 Mach-O object file:
$ swiftc -target armv7-apple-none-macho -enable-experimental-feature Embedded -wmo \
  input1.swift input2.swift ... -c -o output.o

# To build an ARMv7 ELF object file:
$ swiftc -target armv7-none-none-eabi -enable-experimental-feature Embedded -wmo \
  input1.swift input2.swift ... -c -o output.o
```

> Note: 只向 swiftc 传入单个 `.swift` 文件，会生成 `_main`（Mach-O 目标）或 `main`（ELF）符号。在链接期间，这个符号可能会与其他也定义了该符号的目标文件发生冲突。为避免这种情况，请将多个 Swift 文件一起编译，或者使用 `-parse-as-library` 标志。

此外，你可能还需要指定额外的 Clang 和/或 LLVM 标志，让编译器生成与目标平台所需的确切 ISA 和 ABI 相符的代码。

例如，Raspberry Pi Pico / Pico W 应使用 `armv6m-*` 目标三元组来面向 ARMv6-M 架构，但还应使用 `-mfloat-abi=soft` 这个 Clang 选项；如果你想与使用 GNU 工具链构建的库保持 ABI 一致，可能还需要 `-fshort-enums`。要将这些选项传给 Swift，请使用 `-Xcc` 前缀：

```bash
# To build an ELF object file for ARMv6-M with soft float ABI (floating-point arguments passed in integer registers) and "short enums":
$ swiftc -target armv6m-none-none-eabi -enable-experimental-feature Embedded -wmo \
   -Xcc -mfloat-abi=soft -Xcc -fshort-enums \
  input1.swift input2.swift ... -c -o output.o
```

这一点可能并不明显：`-Xcc` 标志通常只用于改变 Clang 导入器的行为，但以这种方式向 Clang 传递标志，同样可以用来指定 LLVM 目标选项，例如选择特定的 CPU 架构（`-march`、`-mcpu`、`-mmcu`）、FPU 单元是否可用（`-mfpu`）、用哪些寄存器传递浮点值（`-mfloat-abi`）等等。

## 与现有嵌入式 SDK 和构建系统集成

在嵌入式开发中，与现有 SDK 集成是非常常见的做法。这通常包括：

1. **配置构建环境**，使用正确的编译器标志、头文件搜索路径和链接器设置，以满足 SDK 的要求。
2. **创建桥接头文件**，将 SDK 中的 C 函数和类型暴露给 Swift。
3. **配置构建系统**，使用正确的标志编译 Swift 代码，并将其与 SDK 的库链接。

大多数嵌入式 SDK 都提供构建系统集成，通常基于 CMake、Make 或它们自己的自定义构建脚本。关于如何与较常见的平台、SDK 和构建系统集成的详细信息和具体示例，请参阅 <doc:IntegratingWithPlatforms>。

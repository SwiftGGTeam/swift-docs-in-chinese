# 嵌入式 Swift

使用嵌入式 Swift 的编译模式和语言模式，以 Swift 开发裸机、嵌入式和独立运行的软件。

## 概述

嵌入式 Swift 提供了一种专为微控制器和其他资源受限设备量身定制的编译模型，可生成体积小巧、独立运行（freestanding）且没有隐藏运行时开销的二进制文件。该模式去除了反射和运行时类型元数据等动态语言特性，代之以编译期特化，使泛型、协议以及其他高级 Swift 特性编译出的代码与传统 C 编译器的输出相当。嵌入式 Swift 还提供完整的 C 和 C++ 互操作性，让你可以与现有的厂商 SDK 和硬件驱动集成，或者完全不使用 SDK，编写纯粹的裸机代码。

> Note: 嵌入式 Swift 目前处于实验阶段。Swift 的公开发布版本尚不支持嵌入式 Swift。详情请参阅 <doc:InstallEmbeddedSwift>。

嵌入式 Swift 还保留了可选类型、泛型和强类型安全等现代语言特性，并支持符合 Unicode 规范的字符串、条件编译，以及适合嵌入式目标的库链接模型。即使目标设备只有几 KB 的可用内存，你也可以依赖 Swift 的全部安全保证。

嵌入式 Swift 严格来说是 Swift 语言的一个*子集*，而不是一种独立的方言，因此为嵌入式 Swift 编写的代码在完整的 Swift 中同样可以编译，并且行为完全一致。这使得你可以借助条件编译在嵌入式目标和完整 Swift 之间共享代码，也可以先在 macOS 或 Linux 上对逻辑进行原型开发或测试，再部署到实体设备上。

有活跃社区支持的开发板包括 Raspberry Pi Pico、多种 STM32 开发板、若干 ESP32 型号，以及基于 nRF52840 的开发板，并且随着社区的发展，还在不断加入更多平台。无论你的目标是哪种硬件，都可以选择与现有的厂商 SDK 集成，或者编写纯粹的裸机代码以获得最大程度的控制。

@Metadata {
    @TechnologyRoot
    @TitleHeading("Platforms")
}

## Topics

### 基础

- <doc:Introduction>
- <doc:Basics>

### 安装与使用

- <doc:InstallEmbeddedSwift>
- <doc:Examples>

### 语言特性

- <doc:LanguageSubset>
- <doc:Strings>
- <doc:ConditionalCompilation>
- <doc:Libraries>
- <doc:ExternalDependencies>
- <doc:Existentials>
- <doc:NonFinalGenericMethods>

### SDK 支持

- <doc:IntegratingWithPlatforms>
- <doc:PortingToNewPlatforms>
- <doc:Baremetal>
<!-- - <doc:IntegrateWithESP> -->
- <doc:IntegrateWithPico>
- <doc:IntegrateWithZephyr>

### 编译器开发与细节

- <doc:ABI>
- <doc:Status>

# ``SwiftJavaDocumentation``

@Metadata {
    @DisplayName("Swift Java 文档")
    @TitleHeading("Interoperability")
}

Swift-Java 项目实现了 Swift 与 Java 之间的互操作。

## 概述

本项目包含用于在 Swift 中调用 Java、以及在 Java 中调用 Swift 的支持包、Java 库、工具和插件。

请参阅与你所关注的互操作方向相关的文章。

### 入门

**SwiftJava** 可以从一种语言生成另一种语言的绑定：对于使用 Swift 代码的 Java，它采用源代码生成；对于使用 Java 库的 Swift，它结合使用 Swift 宏和源代码生成。

生成的绑定取代了手写的 JNI 或 FFM 胶水代码，这类代码既重复又容易出错。对象的生命周期会替你管理：交给 Java 的 Swift 实例与一个 arena 绑定，而 Swift 持有的 Java 对象会保留一个引用，阻止垃圾回收器回收它们。

选择 Swift 与 Java 互操作的理由包括：
- 在现有的 Java 代码库中渐进式采用 Swift
- 复用某个只存在于一个生态系统、而在另一个生态系统中没有直接对应物的库

SwiftJava 提供了几个核心库：
- `SwiftJava`（在 Swift 中调用 Java）——基于 JNI 的支持库和 Swift 宏
- `SwiftKit`（在 Java 中调用 Swift）——为生成的 Java 代码提供支持的库，可使用 JNI 或 FFM 模式
- `swift-java`——用于源代码生成和依赖管理的命令行工具
- 构建工具集成——SwiftPM 插件

如果你更喜欢视频介绍，WWDC 2025 的 [Explore Swift and Java interoperability](https://www.youtube.com/watch?v=QSHO-GUGidA) 讲座快速概览了 SwiftJava 提供的功能和方法。

## Topics

### 支持的功能

- <doc:FeaturesOverview>
- <doc:FeaturesJextract>
- <doc:FeaturesJavaKitMacros>

### 源代码生成

- <doc:SwiftJavaCommandLineTool>
- <doc:SwiftJavaJextract>
- <doc:SwiftJavaWrapJava>
- <doc:SwiftJavaResolve>
- <doc:SwiftPMPlugin>
- <doc:SwiftJavaConfigFile>

### 示例

- <doc:ExampleCommandLineProgram>

### 故障排除与优化

- <doc:ReducingBinarySize>

### Android 支持

- <doc:Android>



# 功能概览

为你的互操作任务选择合适的 swift-java 工具。

## 概述

swift-java 支持两个方向的互操作，每个方向都有一个首选的切入点。请从这里开始，弄清楚哪个工具适合你的任务，然后按照链接查看各个工具的文档。

### 我应该使用哪种模式？

#### 从 Java 调用 Swift

要从 Java 调用 Swift 代码，你需要使用 **jextract**，它有 `jni` 和 `ffm` 两种模式：

- JNI 模式是兼容性更广的选择：它可以在 Android 上使用，并支持更多的语言特性。生成的 Java 源代码以 `javaSourceLevel` 设置为目标，该设置支持 JDK 17 到 25。
- FFM 模式是高性能的选择：它支持的特性较少，并且需要 JDK 25 及以上版本，因为它依赖 [JEP 454: Foreign Function & Memory](https://openjdk.org/jeps/454) API。它可以避免两个运行时之间的部分复制，因此当需要跨边界传输大量数据时，可以考虑使用它。

除非你有只有 FFM 模式才能满足的特定需求，否则请从 JNI 模式开始。切换模式的方法是向命令行工具传递 `--mode jni` 或 `--mode ffm`，或者在使用 <doc:SwiftPMPlugin> 时，在 `swift-java.config` 中设置 `"mode": "jni"` / `"mode": "ffm"`。

#### 从 Swift 调用 Java

只要你的 Swift 程序创建或获取了一个进程内 JVM 的引用，Swift 就可以直接调用 Java 类型。这在 Android 上同样适用。

**JavaKit 宏与 wrap-java 的对比。**

SwiftJava 提供了一组 **Swift 宏**，用于从 Swift 直接调用 Java 类型。<doc:FeaturesJavaKitMacros> 介绍了全部宏及其功能。

- 如果你只需要 Java 库中的一两个入口点，可以手写 `@JavaClass` 及相关的宏（参阅 <doc:FeaturesJavaKitMacros>）。
- 使用 `swift-java wrap-java` 源代码生成功能，为整个 Java API 接口面生成 Swift 包装类型。参阅 <doc:SwiftJavaWrapJava>。

### 演讲与视频

- WWDC25 的 [Explore Swift and Java interoperability](https://www.youtube.com/watch?v=QSHO-GUGidA) 讲座。

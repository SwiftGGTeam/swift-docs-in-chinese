# swift-java jextract

由 `swift-java jextract` 为现有 Swift 代码自动生成的 Java 包装。

## 概述

`jextract` 是 swift-java 中负责 *Java 源代码生成* 的部分。它在理念上与 JDK 的 [`jextract`](https://github.com/openjdk/jextract/) 相似，但它处理的是 Swift，而不是 C 头文件。

你想要暴露的 Swift 库**无需做任何代码修改**。该方法的大致流程如下：

- Swift 源代码被编译为 `.swiftinterface` 文件。
- `swift-java jextract` 读取这些 `.swiftinterface` 文件，并生成 `*.java` 文件。
- 生成的 Java 文件包含用于高效原生调用的代码。

之后，你就可以通过调用生成的方法和构造器，在 Java 中使用该 Swift 库。

你随时可以使用命令行选项 `--help` 获取有关该工具及可用选项的更多指导：

@Snippet(path: "Snippets/SwiftJavaCLIHelp", slice: "jextractHelp")

关于哪些 Swift 语言特性可以被提取，以及每种特性在 Java 端的样子，请参阅 <doc:FeaturesJextract>。

### 模式

jextract 可以在 `jni` 或 `ffm` 两种模式之一下生成绑定。关于如何在两者之间选择，请参阅 <doc:FeaturesOverview>。

> Tip: 使用 `ffm` 模式需要 JDK 25 及以上版本，因为它依赖 [JEP 454: Foreign Function & Memory](https://openjdk.org/jeps/454) API。安装你所选 JDK 发行版的最简单方式是使用 [sdkman](https://sdkman.io)：
>
> ```bash
> curl -s "https://get.sdkman.io" | bash
> sdk install java 25-open
>
> export JAVA_HOME=$(sdk home java 25-open)
> ```

### jextract 的默认行为

只有 `public` 的函数、属性和类型会被导入。

全局 Swift 函数会变成 Java 中一个类的静态函数，该类与 Swift 模块同名：

```swift
// Swift (Sources/SomeModule/Example.swift)

public func globalFunction()
```

会变成：

```java
// Java (SomeModule.java)

public final class SomeModule ... {
    public static void globalFunction() { ... }
}
```

### 由 Java 托管的进程中的主 actor

Swift 库可能会在其公开 API 中或内部使用主 actor。在由 Java 托管的进程中调用 Swift 时，你可能需要将 Swift 的主执行器与宿主的事件循环集成起来。

如果没有适当的集成，调度到主 actor 上的工作可能不会执行，导致异步调用无法完成。所需的集成方式因平台和宿主配置而异。关于 Android，请参阅 <doc:Android>。

## See Also

- <doc:FeaturesJextract>
- <doc:SwiftJavaConfigFile>
- <doc:SwiftPMPlugin>

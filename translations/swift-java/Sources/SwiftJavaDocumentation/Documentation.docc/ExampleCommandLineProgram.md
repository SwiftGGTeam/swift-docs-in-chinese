# 主入口在 Swift 中的命令行程序

构建一个入口点用 Swift 实现的 Java 命令行程序。

## 概述

> Note: 这里的说明是可行的，但我们仍在完善互操作的整体方案。

在这个示例中，程序从 JVM 中启动：一个 Java 类声明了一个 `native` 方法，由 Swift 提供它的实现。本文将逐一介绍你需要的四个部分：加载原生 Swift 库并声明 `native` 入口点的 Java 类、一个 SwiftPM 动态库产品、该入口点的 Swift 实现，以及将它们串联起来的命令行调用。

（如果你想要的是一个启动 JVM 来调用 Java API 的 Swift 可执行程序，请参阅 `Samples/JavaProbablyPrime` 和 <doc:FeaturesJavaKitMacros>。）

### 1. 创建一个包装 Swift 库的 Java 类

首先，定义一个 Java 类，用它加载你的原生 Swift 库，并声明一个进入 Swift 代码的 `native` 入口点：

```java
package org.swift.javakit;

public class HelloSwiftMain {
    static {
        System.loadLibrary("HelloSwift");
    }

    public static native String runSwiftMain(String[] args);

    public static void main(String[] args) {
        System.out.println(runSwiftMain(args));
    }
}
```

在构建 Swift 部分之前，先用 `javac` 将它编译为 `.class` 文件：

```bash
javac Java/src/org/swift/javakit/HelloSwiftMain.java
```

### 2. 创建 Swift 库

上面创建的 Java 类会加载一个原生库 `HelloSwift`，这个库需要包含 `org.swift.javakit.HelloSwiftMain` 类中 `main` 方法的定义。`HelloSwift` 应当定义为一个 SwiftPM 动态库产品：

```swift
  products: [
    .library(
      name: "HelloSwift",
      type: .dynamic,
      targets: ["HelloSwift"]
    ),
  ]
```

并带有一个依赖 `SwiftJava` 的关联 target：

```swift
  .target(
     name: "HelloSwift",
     dependencies: [
       .product(name: "ArgumentParser", package: "swift-argument-parser"),
       .product(name: "SwiftJava", package: "swift-java")
     ])
```

### 3. 用 Swift 实现 Java 原生方法

`native` 方法的实现位于该 Java 类的 Swift 包装类型的一个 `@JavaImplementation` 扩展中。使用 `@JavaClass` 声明包装类型，在一个 `NativeMethods` 协议中列出 `native` 方法，并用 `@JavaMethod` 标记每个实现。`static native` 方法由一个接受 `environment: JNIEnvironment` 参数的 `static func` 来实现：

```swift
import SwiftJava

@JavaClass("org.swift.javakit.HelloSwiftMain")
open class HelloSwiftMain: JavaObject {
}

protocol HelloSwiftMainNativeMethods {
  static func runSwiftMain(_ args: [String], environment: JNIEnvironment) -> String
}

@JavaImplementation("org.swift.javakit.HelloSwiftMain")
extension HelloSwiftMain: HelloSwiftMainNativeMethods {
  @JavaMethod
  static func runSwiftMain(_ args: [String], environment: JNIEnvironment) -> String {
    "Command line arguments are: \(args)"
  }
}
```

> Important: 这里要使用 `@JavaMethod static func`，而不是 `@JavaStaticMethod`。`@JavaStaticMethod` 声明的是一个由 Swift *调用*的 Java 静态方法；而 `@JavaImplementation` + `@JavaMethod` 是为 Java `native` 方法*提供*实现。

使用 `swift build` 构建这个库，然后找到包含所生成共享库（根据平台不同，为 `libHelloSwift.dylib`、`libHelloSwift.so` 或 `HelloSwift.dll`）的目录。它通常位于 `.build/debug/` 中。

### 4. 整合所有部分

最后，在命令行中运行程序：

```bash
java -cp Java/src \
  -Djava.library.path=$(PATH_CONTAINING_HELLO_SWIFT)/ \
  org.swift.javakit.HelloSwiftMain -v argument
```

这会打印出 Swift 所看到的命令行参数 `-v` 和 `argument`。

### 附加内容：Swift argument parser

处理 Java 传给你的参数，最简单的方式是使用 [Swift argument parser 库](https://github.com/apple/swift-argument-parser)。声明一个 `ParsableCommand`，然后在原生方法的实现中将参数解析到其中：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ArgumentParserMainSwift.swift", slice: "argumentParserImplementation")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/ArgumentParserMainJava", slice: "argumentParserMain")
   }
}

注意，这个命令是一个单独的 `ParsableCommand` 类型，而不是 `@JavaClass` 包装类型本身：包装类型是一个由 Java 实例支撑的类，因此它无法同时满足 `ParsableCommand` 的值语义。

`Samples/JavaKitSampleApp` 包含这个示例，以及调用 Java 入口点并检查解析结果的运行时测试。

## See Also

- <doc:FeaturesJavaKitMacros>
- <doc:SwiftJavaCommandLineTool>

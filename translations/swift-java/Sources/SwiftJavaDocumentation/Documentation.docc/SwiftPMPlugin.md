# SwiftPM 插件

swift-java 的 SwiftPM 插件会在构建期间自动调用 `swift-java` 命令行工具。

## 概述

共有三个插件，你只需引入 target 所需的那些：

| 插件                 | 作用                                                                                            |
|----------------------|-------------------------------------------------------------------------------------------------|
| `SwiftJavaPlugin`    | 运行 `wrap-java`，为 `swift-java.config` 中列出的 Java 类生成 Swift 包装，并在此之前先解析所有声明的 Maven `dependencies`。 |
| `JExtractSwiftPlugin`| 运行 `jextract`，为 target 的 Swift 源代码生成 Java 绑定（以及 Swift thunk）。                   |
| `JavaCompilerPlugin` | 使用 `javac` 编译与 Swift target 放在一起的 `.java` 源文件。                                     |

### 安装插件

添加 `swift-java` 包依赖，并在 target 上列出这些插件：

```swift
// swift-tools-version: 6.1

import PackageDescription

let package = Package(
  name: "MyProject",

  products: [
    .library(
      name: "MyProject",
      type: .dynamic,
      targets: ["MyProject"]
    ),
  ],

  dependencies: [
    .package(url: "https://github.com/swiftlang/swift-java", branch: "main"),
  ],

  targets: [
    .target(
      name: "MyProject",
      dependencies: [
        .product(name: "SwiftJava", package: "swift-java"),
      ],
      swiftSettings: [
        // Some swift-java generated code is not yet compatible with Swift 6 language mode
        .swiftLanguageMode(.v5)
      ],
      plugins: [
        // Include only the plugins you need
        .plugin(name: "JavaCompilerPlugin", package: "swift-java"),
        .plugin(name: "JExtractSwiftPlugin", package: "swift-java"),
        .plugin(name: "SwiftJavaPlugin", package: "swift-java"),
      ]
    ),
  ]
)
```

> Note: 根据使用场景，swift-java 可能需要运行 Gradle 或访问 Swift 包之外的文件。尤其是解析 Maven `dependencies` 需要网络访问。由于 SwiftPM 沙盒会阻止这些操作，在这些情况下请向 `swift build` 传入 `--disable-sandbox`。请参阅 <doc:SwiftJavaResolve>。

### 处理跨模块的 Swift 类型依赖

你运行 jextract 的模块可能会暴露来自其他模块的类型。

在这种情况下，还要为另一个模块添加 `swift-java.config` 并进行相应配置。之后插件在主模块中运行时，会识别出该依赖（因为你的 Swift 模块依赖于另一个模块），并检测到那里的 swift-java 配置。

这样，源代码生成器就能知道另一个模块所生成源代码的位置及其 Java 包，从而在你的主模块中编译这些生成的源代码。

## See Also

- <doc:SwiftJavaConfigFile>
- <doc:SwiftJavaResolve>
- <doc:SwiftJavaWrapJava>
- <doc:SwiftJavaJextract>

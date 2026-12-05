# swift-java wrap-java

由 `swift-java wrap-java` 为现有 Java 代码自动生成的 Swift 包装。

## 概述

`wrap-java` 是“在 Swift 中调用 Java”互操作中负责源代码生成的那一半。将它指向一个 classpath（一个 JAR、一个 Maven 产物，或者 JDK 本身），它就会为你要求包装的每个公开 Java 类型生成 Swift 文件，这些文件使用 `@JavaClass`、`@JavaMethod`、`@JavaField` 及相关的 JavaKit 宏。

使用 `wrap-java` 可以将整个 Java 库暴露给 Swift，而无需手写每一个声明。如果你只需要少数几个类型，或者你正在用 Swift 实现 `native` 方法，请直接使用 JavaKit 宏，参见 <doc:FeaturesJavaKitMacros>。

关于哪种互操作工具适合你的任务，请参阅 <doc:FeaturesOverview>。

你随时可以使用命令行选项 `--help` 获取有关该工具及可用选项的更多指导：

@Snippet(path: "Snippets/SwiftJavaCLIHelp", slice: "wrapJavaHelp")

### 工作流程

典型的流水线包含三个步骤，不过 SwiftPM 插件可以替你完成所有步骤。

### 1. 发现：swift-java configure

给定一个 JAR，`swift-java configure --jar` 会遍历其中的公开类，并写出一个 `swift-java.config` 文件，列出每个 Java 类型及其建议的 Swift 名称。如果你手动编写配置，可以跳过这一步。

```bash
swift-java configure --jar \
  --swift-module MyLib \
  -o Sources/MyLib \
  --cp path/to/library.jar
```

### 2. 解析 Maven 依赖：swift-java resolve

对于 Maven 产物，`swift-java resolve` 会下载依赖并生成一个 `.swift-java.classpath` 文件，`wrap-java` 和运行时会自动读取该文件。

```bash
swift-java resolve \
  --swift-module JavaCommonsCSV \
  -o .build/plugins/outputs/JavaCommonsCSV \
  "org.apache.commons:commons-csv:1.10.0"
```

### 3. 生成包装：swift-java wrap-java

`wrap-java` 读取配置和 classpath，为每个 Java 类写出一个 Swift 文件（或者一个合并后的文件，参见下文的 `singleSwiftFileOutput`）。

```bash
swift-java wrap-java \
  --swift-module JavaSieve \
  -o Sources/JavaSieve/generated \
  --config Sources/JavaSieve/swift-java.config \
  --depends-on SwiftJava=Sources/SwiftJava/swift-java.config \
  --depends-on JavaUtil=Sources/JavaStdlib/JavaUtil/swift-java.config
```

### SwiftPM 插件

大多数项目**不会**直接调用 CLI。`SwiftJavaPlugin` 构建工具插件（参见 `Plugins/SwiftJavaPlugin/SwiftJavaPlugin.swift`）会检测每个 target 中的 `swift-java.config`，解析 Maven 依赖，并在构建时运行 `wrap-java`，整个过程对你透明。

在你的 `Package.swift` 中接入它：

```swift
.executableTarget(
  name: "MyApp",
  dependencies: ["JavaCommonsCSV"],
  plugins: [
    .plugin(name: "SwiftJavaPlugin", package: "swift-java"),
  ]
)
```

关于该插件的完整约定，请参阅 <doc:SwiftPMPlugin>。

### swift-java.config 模式（wrap-java 字段）

完整的模式记录在 <doc:SwiftJavaConfigFile> 中。与 `wrap-java` 相关的字段如下：

| 字段                      | 类型              | 用途                                                                                        |
|---------------------------|-------------------|---------------------------------------------------------------------------------------------|
| `classes`                 | `[String: String]`| 将 Java 规范类名映射到 Swift 类型名，例如 `"java.math.BigInteger": "BigInteger"`。          |
| `classpath`               | `String`          | 以冒号分隔的 Java classpath 条目。                                                          |
| `javaFilterInclude`       | `[String]`        | 扫描时只包装与这些包前缀匹配的类型。                                                        |
| `javaFilterExclude`       | `[String]`        | 跳过这些包；或者使用 `Class#method` 形式跳过单个方法。                                      |
| `sourceCompatibility`     | `JavaVersion`     | 针对此 Java SE 版本编译被包装的 API 接口（`17`、`18`、`21`、`22`、`24`、`25`）。            |
| `targetCompatibility`     | `JavaVersion`     | 为此 Java SE 版本生成 class 文件，支持的取值与上一项相同。                                  |
| `singleSwiftFileOutput`   | `String`          | 如果设置了此项，则将所有生成的代码放入这一个 Swift 文件中，而不是每个类一个文件。           |

该配置文件是 JSON5 格式，因此允许使用 `//` 和 `/* */` 注释。

### 演练：包装一个 JDK 类

最简单的示例：包装 `java.math.BigInteger`，并用它来测试素性。参见 `Samples/JavaProbablyPrime/`。

@TabNavigator {
   @Tab("swift-java.config") {
      @Snippet(path: "Snippets/WrapJavaProbablyPrimeConfig")
   }
   @Tab("Swift") {
      @Snippet(path: "Snippets/WrapJavaProbablyPrimeSwift.swift", slice: "probablyPrime")
   }
}

### 演练：包装外部 JAR

`Samples/JavaSieve/` 包装了一个第三方 Java 库（一个基于二次筛法的素数查找器），以及用于访问枚举常量的 `java.math.RoundingMode`。其配置同时列出了 classpath 和要包装的目标类。

@TabNavigator {
   @Tab("swift-java.config") {
      @Snippet(path: "Snippets/WrapJavaSieveConfig")
   }
   @Tab("Swift") {
      @Snippet(path: "Snippets/WrapJavaSieveSwift.swift", slice: "sieveUsage")
   }
}

### 演练：Maven 依赖

`Samples/JavaDependencySampleApp/` 直接从 Maven Central 包装 `org.apache.commons:commons-csv`。这里的配置几乎可以为空，因为 `swift-java resolve` 和插件会填充 classpath。

@TabNavigator {
   @Tab("swift-java.config") {
      @Snippet(path: "Snippets/WrapJavaDependencyConfig")
   }
   @Tab("Swift") {
      @Snippet(path: "Snippets/WrapJavaDependencySwift.swift", slice: "dependencyUsage")
   }
}

### 功能矩阵

图例：✅ 支持，❌ 不支持，🟡 部分支持 / 开发中。

| 功能                                                                             | 支持情况 |
|----------------------------------------------------------------------------------|---------|
| 自动包装 classpath 上的每个公开类                                                | ✅       |
| 自动包装接口（作为 `@JavaInterface`）                                            | ✅       |
| 将 Java 枚举自动包装为 Swift 枚举                                                | ❌       |
| 将 Java 枚举自动包装为带有静态字段常量的类                                       | ✅       |
| 嵌套类                                                                           | 🟡      |
| 泛型类（使用 Java 类型擦除）                                                     | 🟡      |
| 通过 `--depends-on Module=path/config` 支持跨模块依赖                            | ✅       |
| 按包作用域进行包含 / 排除过滤                                                    | ✅       |
| 方法级排除（`javaFilterExclude: ["Class#method"]`）                              | ✅       |
| 通过 `swift-java resolve` 解析 Maven 依赖                                        | ✅       |
| 从 `.swift-java.classpath` 文件自动发现 classpath                                | ✅       |
| 每个类一个 Swift 文件，或者一个合并后的文件（`singleSwiftFileOutput`）           | ✅       |
| 镜像 Java 包的目录结构                                                           | ✅       |
| 根据 Android 的 `api-versions.xml` 生成 `@available` 注解                         | ✅       |
| 仅使用 JAR 的工作流程（`swift-java configure --jar` -> `wrap-java`）             | ✅       |
| SwiftPM 插件自动调用                                                             | ✅       |

### 另请参阅

- <doc:FeaturesJavaKitMacros>——`wrap-java` 所生成代码底层使用的宏接口。
- <doc:SwiftJavaCommandLineTool>——`swift-java` CLI（所有子命令）的完整参考。
- <doc:SwiftPMPlugin>——插件如何在普通的 `swift build` 中驱动 `wrap-java`。

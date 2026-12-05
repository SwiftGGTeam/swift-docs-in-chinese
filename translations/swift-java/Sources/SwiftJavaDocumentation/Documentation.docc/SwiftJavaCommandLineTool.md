# swift-java

`swift-java` 命令行工具提供了多种方式，来操作启用了 Java 互操作的项目。

## 概述

`swift-java` 命令行工具提供了多种模式，你可以用它们来让 Swift 代码和 Java 代码做好相互交互的准备。

如有疑问，你随时可以使用命令行的 `--help` 获取有关该工具及可用选项的更多指导：

@Snippet(path: "Snippets/SwiftJavaCLIHelp", slice: "mainHelp")

### 将 Java 类暴露给 Swift：swift-java wrap-java

`swift-java` 使用 Java 的运行时反射机制，将所请求的 Java 类转换为它们在 Swift 中的投影。输出是若干 Swift 源文件，每个 Java 类对应一个。你可以通过以下命令查看它的帮助：

```bash
swift-java help wrap-java
```

生成类似下面的帮助输出：

@Snippet(path: "Snippets/SwiftJavaCLIHelp", slice: "wrapJavaHelp")

例如，本仓库中的 `JavaUtilJar` 模块就是用下面的命令行生成的：

```bash
swift-java wrap-java \
  --swift-module JavaStdlib/JavaUtilJar \
  -o Sources/JavaStdlib/JavaUtilJar/generated \
  --config Sources/JavaStdlib/JavaUtilJar/swift-java.config \
  --depends-on SwiftJava=Sources/SwiftJava/swift-java.config \
  --depends-on JavaUtil=Sources/JavaStdlib/JavaUtil/swift-java.config
```

用于重新生成内置 Java 标准库绑定的完整调用，请参阅 `scripts/wrap-java-generate.sh`。

`--swift-module` 参数是代码生成到的 Swift 模块的名称。

每个 `--depends-on` 选项接受 `<swift module name>=<swift-java.config path>` 形式的值，用来告诉 swift-java 哪些其他 Java 类已经被转换为 Swift。例如，如果你的 Java 类使用了 `java.net.URL`，就要在这里把 `JavaNet` 的配置文件作为依赖包含进来。

`-o` 选项指定输出目录。它通常是 `Sources/<module name>/generated` 或类似的目录，以便将生成的 Swift 文件与手写的文件分开。如果想在终端中查看输出而不是将文件写入磁盘，请为该选项传入 `-`。

`--config` 选项指向一个 `swift-java.config` 文件，其中列出了要转换的类及其对应的 Swift 类型名。该工具会为每个类输出一个 `.swift` 文件，并对任何无法转换为 Swift 的公开 API 给出警告。最常见的警告是由于缺少 Java 类的 Swift 投影而产生的。例如，这里我们没有转换 Java 类 `java.util.zip.ZipOutputStream` 和 `java.io.OutputStream`（也没有为它们提供转换清单）：

```
warning: Unable to translate 'java.util.jar.JarOutputStream' superclass: Java class 'java.util.zip.ZipOutputStream' has not been translated into Swift
warning: Unable to translate 'java.util.jar.JarOutputStream' constructor: Java class 'java.io.OutputStream' has not been translated into Swift
warning: Unable to translate 'java.util.jar.JarInputStream' method 'transferTo': Java class 'java.io.OutputStream' has not been translated into Swift
```

这类警告意味着某些信息在 Swift 中无法静态获得：父类将是未知的（因此会被假定为 `JavaObject`），或者受影响的构造函数和方法不会被转换。如果你不需要这些 API，可以放心地忽略这些警告。这些 API 仍然可以通过 JNI 动态调用。

### 扫描 Jar 文件：swift-java configure --jar

`swift-java configure --jar` 会扫描给定的输入 Jar 文件中的所有公开类，并写出一个 `swift-java.config` 文件，将 Jar 中的每个 Java 类映射到一个 Swift 类型。你可以用它导入整个 Java jar 的 API 接口面，然后使用生成的配置文件调用 `swift-java wrap-java` 来生成 Swift 包装代码。

# swift-java resolve

下载 Java 依赖，供 Swift 构建使用。

## 概述

`swift-java resolve` 读取 <doc:SwiftJavaConfigFile> 中声明的 Java 依赖并获取它们，然后将一个 `<SwiftModule>.swift-java.classpath` 文件写入 `--output-directory`。

`swift-java` 命令会搜索 `*.swift-java.classpath` 文件，并将它们组装成用于 Java 操作的 classpath；`wrap-java` 在为 Swift 包装 Java 类时会使用该 classpath。

你随时可以使用命令行选项 `--help` 获取有关该工具及可用选项的更多指导：

@Snippet(path: "Snippets/SwiftJavaCLIHelp", slice: "resolveHelp")

### 示例

你可以在命令行上显式使用 `swift-java resolve`：

```bash
swift-java resolve \
  --swift-module JavaCommonsCSV \
  -o .build/plugins/outputs/JavaCommonsCSV \
  "org.apache.commons:commons-csv:1.12.0"
```

或者，在 `swift-java.config` 配置文件中以 gradle 格式 `<groupID>:<artifactID>:<version>` 写入依赖标识符，如下所示：

```json
{
  "dependencies": [
    "org.apache.commons:commons-csv:1.12.0"
  ]
}
```

这样 `swift build` 就能自动解析并获取 Java 依赖。由于获取依赖需要网络访问，而 SwiftPM 沙盒会阻止网络访问，因此构建此类包时必须传入 `--disable-sandbox`。关于构建插件在这方面的注意事项，请参阅 <doc:SwiftPMPlugin>。

> Tip: 请参阅 `Samples/JavaDependencySampleApp`，其中完整展示了这种模式的用法。

## See Also

- <doc:SwiftJavaWrapJava>
- <doc:SwiftJavaConfigFile>
- <doc:SwiftPMPlugin>

# 启用命令插件

@Metadata {
    @Available("Swift", introduced: "5.6")
}

使用来自其他包的命令插件扩展包管理器命令。

## 概述

要使用来自其他包的插件，请添加对提供该插件的包的依赖。这样，包就可以访问该依赖中的任何插件。

### 添加依赖

例如，要启用 [swift-docc-plugin](https://github.com/swiftlang/swift-docc-plugin) 中的插件，请将它添加为依赖：

```swift
let package = Package(
    // name, platforms, products, etc.
    dependencies: [
        // other dependencies
        .package(url: "https://github.com/swiftlang/swift-docc-plugin",
                 from: "1.0.0"),
    ],
    targets: [
        // targets
    ]
)
```

### 查看可用的插件

运行 `swift package plugin --list` 查看可用的插件。有关 plugin 命令的完整文档，请参阅 <doc:PackagePlugin>。

使用 `swift package` 加上插件名来调用可用的插件，并提供所需的参数或选项。例如，下面的命令调用了 [swift-docc-plugin](https://github.com/swiftlang/swift-docc-plugin) 中的 `generate-documentation` 命令。

```bash
swift package generate-documentation
```

### 向插件传递参数和标志

包管理器会将调用动词之后的所有命令行参数和标志传递给插件。

例如，如果你的包有多个 target，你可能想用参数 `--target` 指定其中一个 target。下面是更新后的示例，它预览假想的 target `MyTarget`：

```bash
swift package generate-documentation --target MyTarget
```

### 免除沙盒限制

对于需要写入文件系统的命令插件，如果 `swift package` 是从控制台调用的，包管理器会请求用户批准；否则会拒绝该请求。在调用 `swift package` 时传入 `--allow-writing-to-package-directory` 标志，可以不经询问直接允许该请求——这在持续集成环境中尤其有用。

类似地，使用 `--allow-network-connections` 标志可以在不显示提示的情况下允许网络连接。

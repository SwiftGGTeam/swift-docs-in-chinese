# 减小二进制文件大小

使用 `jextract` 工具将 Swift API 包装为 Java 库时，有几个编译器和链接器选项可以剥离原本会被保留下来的死代码，从而大幅减小最终的二进制文件大小。

## 概述

下面的编译器和链接器选项会剥离 JNI 从不调用的 Swift 符号，再对由此产生的不可达代码进行死代码剥离，从而精简最终发布的库。将它们组合使用，与默认的 release 构建相比，可以显著减小最终 `.so`/`.dylib` 的大小。

### 要求

完整的二进制大小优化需要 **Swift 6.3 或更高版本**。Swift 6.3 引入了 `@used` 特性，`JExtractSwiftPlugin` 会把它附加到每个生成的 JNI 入口点上，这样编译器就无法在链接器看到它们之前将其消除。

### 生成的版本脚本

在 JNI 模式下使用 `jextract` 工具时，`JExtractSwiftPlugin` 会在生成 Swift thunk 的同时，自动生成一个链接器版本脚本。版本脚本将每个 JNI 入口点列为 `global:` 导出，并用 `local: *` 隐藏其余所有内容，从而让链接器能够精确控制哪些符号必须保留，并允许它丢弃所有内部 Swift 符号。

该文件会写入插件的工作目录：

```
.build/plugins/outputs/<PackageName>/<TargetName>/JExtractSwiftPlugin/swift-java-jni-exports.map
```

### 优化标志

将以下标志组合使用，可以生成尽可能小的二进制文件：

| 标志 | 作用 |
|---|---|
| `-Xswiftc -Osize` | 针对二进制大小而非速度进行优化 |
| `-Xlinker --version-script=<path>` | 将导出的符号限制为 JNI 入口点；在动态符号表中隐藏内部 Swift 符号 |
| `--experimental-lto-mode=full` | 跨所有模块进行完整的链接时优化 |
| `-Xfrontend -internalize-at-link` | 在链接时将 Swift 符号内部化，使链接器能够消除更多死代码 |

### Package.swift

将不依赖动态路径的标志直接添加到你的 `Package.swift` 中，并限定为仅在针对 Android 的 release 构建中生效：

```swift
import PackageDescription

let package = Package(
  name: "MyLibrary",
  products: [
    .library(name: "MySwiftLibrary", type: .dynamic, targets: ["MySwiftLibrary"])
  ],
  dependencies: [
    .package(url: "https://github.com/swiftlang/swift-java", from: "0.1.0"),
  ],
  targets: [
    .target(
      name: "MySwiftLibrary",
      dependencies: [
        .product(name: "SwiftJava", package: "swift-java")
      ],
      swiftSettings: [
        .unsafeFlags(
          ["-Osize", "-Xfrontend", "-internalize-at-link"],
          .when(platforms: [.android], configuration: .release)
        ),
      ],
      plugins: [
        .plugin(name: "JExtractSwiftPlugin", package: "swift-java")
      ]
    )
  ]
)
```

然后在调用构建时，通过命令行传入其余的标志：

```bash
swift build \
  --swift-sdk aarch64-unknown-linux-android28 \
  -c release \
  --experimental-lto-mode=full \
  -Xlinker --version-script=.build/plugins/outputs/MyLibrary/MySwiftLibrary/JExtractSwiftPlugin/swift-java-jni-exports.map
```

> Tip: 请根据你的包名和 target 名调整 `--version-script` 路径。如果你不确定确切的路径，可以在第一次构建后运行 `find .build/plugins/outputs -name swift-java-jni-exports.map`。

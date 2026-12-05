# Artifact Bundle 参考

阅读并理解 artifact bundle 中的 JSON 清单。

## 概述

artifact bundle 是一个扩展名为 `.artifactbundle` 的目录，其中包含一个或多个预构建的二进制产物（artifact）。该目录的顶层是一个 `info.json` 清单，用于描述 bundle 中的产物。

本文介绍 `info.json` 的模式（schema）。`binaryTarget` 声明使用 `executable` 和 `staticLibrary` 这两种产物类型来表示命令行工具和 C-ABI 静态库。关于如何创建使用静态库 artifact bundle 的 C 语言 target，请阅读 <doc:CreatingCLanguageTargets>。要将二进制 target 添加为依赖，请阅读 <doc:AddingDependencies>。

## 清单结构

```json
{
    "schemaVersion": "1.0",
    "artifacts": {
        "<artifact-name>": { }
    }
}
```

- term schemaVersion: 标识清单模式版本的字符串。Swift 包管理器接受 `1.0`、`1.1` 和 `1.2`；其他任何值都会解析失败。各版本之间的差异请参阅 [schemaVersion 历史](#schemaVersion-历史)。
- term artifacts: 将产物名称映射到 `Artifact` 对象的字典。该名称是包作者在 `binaryTarget` 声明中引用的标识符。

## Artifact

```json
{
    "type": "executable",
    "version": "1.0.0",
    "variants": [ ]
}
```

- term type: 产物的种类。请参阅 [Artifact 类型取值](#Artifact-类型取值)。
- term version: 表示产物版本的字符串，其格式与开发者选择该产物时使用的格式一致。
- term variants: `Variant` 对象的数组，产物的每个平台/架构构建对应一个对象。

### Artifact 类型取值

| 值 | 描述 | 参考 |
|---|---|---|
| `executable` | 命令行可执行工具 | [SE-0305](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0305-swiftpm-binary-target-improvements.md) |
| `staticLibrary` | C-ABI 静态库，带有头文件和可选的模块映射 | [SE-0482](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0482-swiftpm-static-library-binary-target-non-apple-platforms.md) |
| `swiftSDK` | 用于交叉编译的 Swift SDK | [SE-0387](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md) |
| `crossCompilationDestination` | `swiftSDK` 的原始名称。Swift 包管理器仍然接受该名称并会发出警告，但并未正式弃用它。 | [SE-0387](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md) |
| `experimentalWindowsDLL` | 对 Windows DLL 的实验性支持 | |

`swiftSDK` 和 `crossCompilationDestination` bundle 还附带一个同级的 `swift-sdk.json` 文件，其中包含本参考未涵盖的其他字段。完整的 `swiftSDK` 模式请参阅 [SE-0387](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md)。

`experimentalWindowsDLL` 类型用于一种特定场景：可执行 target 在运行时需要 DLL。bundle 会把所需的 DLL 放在与可执行文件相同的 bin 路径中，以便可执行文件加载它们。目前没有其他方式可以替代这种形式的预构建二进制文件，因此 Swift 包管理器会继续接受该类型。

`ArtifactType` 没有 `dynamicLibrary` 成员。

## Variant

```json
{
    "path": "relative/path/to/binary",
    "supportedTriples": ["x86_64-apple-macosx"],
    "staticLibraryMetadata": { }
}
```

- term path: 此变体的二进制文件路径，相对于 bundle 根目录。
- term supportedTriples: 此变体支持的目标三元组字符串数组。清单解析器将该字段视为可选字段，但缺少该字段时会发生什么取决于产物类型。请为每个变体都提供该字段。
  - 对于 `executable` 和 `experimentalWindowsDLL` 产物，缺少 `supportedTriples` 会产生错误。
  - 对于 `staticLibrary` 产物，缺少 `supportedTriples` 不算清单错误。此时该变体不匹配任何平台，Swift 包管理器也不会对此发出警告。随后构建会失败，具体的失败方式取决于构建系统。Swift Build 构建系统可能会在链接时因为为其他平台构建的归档文件而失败；原生构建系统则会在处理库的头文件时失败。
  - Swift 包管理器在比较三元组时会忽略其中的操作系统版本。列出了 `arm64-apple-macosx` 的变体可以匹配 `arm64-apple-macosx15.0` 这一主机三元组。
- term staticLibraryMetadata: 可选的 `StaticLibraryMetadata` 对象，存在于供 Swift target 导入的 `staticLibrary` 变体中。

## StaticLibraryMetadata

```json
{
    "headerPaths": ["include"],
    "moduleMapPath": "include/simple.modulemap"
}
```

- term headerPaths: 路径数组，指向包含该库公共头文件的目录，路径相对于 bundle 根目录。
- term moduleMapPath: 可选路径，指向该库的模块映射，路径相对于 bundle 根目录。模块映射让 Swift 可以导入库。每个变体只支持一个模块映射。

## 清单示例

### executable

```json
{
    "schemaVersion": "1.0",
    "artifacts": {
        "protocol-buffer-compiler": {
            "type": "executable",
            "version": "3.5.1",
            "variants": [
                {
                    "path": "x86_64-apple-macosx/protoc",
                    "supportedTriples": ["x86_64-apple-macosx"]
                },
                {
                    "path": "x86_64-unknown-linux-gnu/protoc",
                    "supportedTriples": ["x86_64-unknown-linux-gnu"]
                }
            ]
        }
    }
}
```

### staticLibrary

一个多平台、多架构的静态库，改编自 `Fixtures/BinaryLibraries/Static/Package1/Simple.artifactbundle/info.json`：

```json
{
    "schemaVersion": "1.0",
    "artifacts": {
        "simple": {
            "type": "staticLibrary",
            "version": "1.0.0",
            "variants": [
                {
                    "path": "dist/macOS/libSimple.a",
                    "supportedTriples": ["arm64-apple-macosx", "x86_64-apple-macosx"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/simple.modulemap"
                    }
                },
                {
                    "path": "dist/linux/libSimple_x86_64.a",
                    "supportedTriples": ["x86_64-unknown-linux-gnu"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/simple.modulemap"
                    }
                },
                {
                    "path": "dist/windows/Simple_x86_64.lib",
                    "supportedTriples": ["x86_64-unknown-windows-msvc"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/simple.modulemap"
                    }
                }
            ]
        }
    }
}
```

该测试夹具还包含 Linux `arm64`、Windows `arm64`、FreeBSD `arm64` 和 FreeBSD `x86_64` 变体。为简洁起见，本示例每个平台系列只展示一个变体。

### 审查静态库产物

Swift 包管理器提供了 `swift package experimental-audit-binary-artifact <path>` 命令，用于扫描静态库二进制产物中的未定义符号。

## schemaVersion 历史

| 版本 | 新增内容 | 参考 |
|---|---|---|
| `1.0` | 基线：`executable` 产物 | [SE-0305](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0305-swiftpm-binary-target-improvements.md) |
| `1.1` | `swiftSDK`/`crossCompilationDestination` 产物 | [SE-0387](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md) |
| `1.2` | `staticLibrary` 产物和 `staticLibraryMetadata` | [SE-0482](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0482-swiftpm-static-library-binary-target-non-apple-platforms.md) |

## See Also

- [SE-0305：包管理器二进制 target 改进](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0305-swiftpm-binary-target-improvements.md)
- [SE-0387：用于交叉编译的 Swift SDK](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md)
- [SE-0482：二进制静态库依赖](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0482-swiftpm-static-library-binary-target-non-apple-platforms.md)
- <doc:CreatingCLanguageTargets>
- <doc:ModuleMapReference>
- <doc:DebuggingModuleMaps>
- <doc:AddingDependencies>

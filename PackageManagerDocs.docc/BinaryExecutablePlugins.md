# 向包插件分发可执行文件

将预构建的命令行工具打包到 artifact bundle 中，以便包插件运行它们。

## 概述

artifact bundle 既可以包含库，也可以包含可执行文件。构建工具插件可以直接运行 bundle 中的可执行文件，而无需从源代码构建它。这非常适合那些在每个平台上需要不同二进制文件的工具。

bundle 为此使用 `executable` 产物类型。完整的清单模式请阅读 <doc:ArtifactBundleReference>。

### 组织 bundle 的结构

将每个平台对应的可执行文件放到 bundle 中的一个目录里：
```
MyTool.artifactbundle/
├── info.json
└── bin/
    ├── mytool-macos-x86_64
    ├── mytool-macos-arm64
    ├── mytool-linux-x86_64
    └── mytool-linux-arm64
```
在 `info.json` 中描述每个可执行文件：
```json
{
    "schemaVersion": "1.0",
    "artifacts": {
        "MyTool": {
            "type": "executable",
            "version": "1.0.0",
            "variants": [
                {
                    "path": "bin/mytool-macos-x86_64",
                    "supportedTriples": ["x86_64-apple-macosx"]
                },
                {
                    "path": "bin/mytool-macos-arm64",
                    "supportedTriples": ["arm64-apple-macosx"]
                },
                {
                    "path": "bin/mytool-linux-x86_64",
                    "supportedTriples": ["x86_64-unknown-linux-gnu"]
                },
                {
                    "path": "bin/mytool-linux-arm64",
                    "supportedTriples": ["aarch64-unknown-linux-gnu"]
                }
            ]
        }
    }
}
```
可执行文件变体不使用 `staticLibraryMetadata`。每个可执行文件变体都需要 `supportedTriples`。如果可执行文件变体省略了该字段，Swift 包管理器会报告错误。

### 声明二进制 target 和插件

将该 bundle 声明为二进制 target。然后将该二进制 target 列为插件的依赖：
```swift
// Package.swift
let package = Package(
    name: "MyPlugin",
    products: [
        .plugin(name: "MyBuildToolPlugin", targets: ["MyBuildToolPlugin"])
    ],
    targets: [
        .binaryTarget(
            name: "MyTool",
            url: "https://github.com/org/mytool/releases/download/v1.0.0/MyTool.artifactbundle.zip",
            checksum: "<checksum>"
        ),
        .plugin(
            name: "MyBuildToolPlugin",
            capability: .buildTool(),
            dependencies: ["MyTool"]
        )
    ]
)
```
要计算校验和，请对归档文件运行 `swift package compute-checksum`。

### 在插件中运行工具

通过名称向插件上下文请求该工具。上下文会返回与构建主机匹配的可执行文件的 URL。将该 URL 传给构建命令：
```swift
// Plugins/MyBuildToolPlugin/plugin.swift
import Foundation
import PackagePlugin

@main
struct MyBuildToolPlugin: BuildToolPlugin {
    func createBuildCommands(
        context: PluginContext,
        target: Target
    ) async throws -> [Command] {
        let tool = try context.tool(named: "MyTool")

        return [
            .buildCommand(
                displayName: "Running MyTool",
                executable: tool.url,
                arguments: ["--input", target.directoryURL.path],
                inputFiles: target.sourceFiles.map(\.url),
                outputFiles: []
            )
        ]
    }
}
```
基于 URL 的 `tool.url` 和 `directoryURL` 属性要求 `// swift-tools-version` 为 6.0 或更高版本。更早的工具版本使用 `path` 属性，这些属性已被弃用。

## See Also

- <doc:ArtifactBundleReference>
- <doc:Plugins>

# 创建 artifact bundle

将适用于多个平台的预构建静态库打包成一个 artifact bundle。

## 概述

artifact bundle 包含预构建的二进制文件、它们的头文件以及一个 JSON 清单。包作者在 `binaryTarget` 声明中引用该 bundle。

要创建 bundle，你需要完成以下步骤：

1. 为你支持的每个平台构建一个静态库。
2. 在 bundle 目录中布置好库、头文件和模块映射。
3. 编写 `info.json` 清单。
4. 归档 bundle 并计算其校验和。

本文为一个 C 或 C++ 库构建 bundle。本文使用的是 bundle 的 `staticLibrary` 产物类型。要查看清单中的所有字段，请阅读 <doc:ArtifactBundleReference>。

### 前提条件

- Swift 工具链，其中包含 Swift 包管理器。
- C 或 C++ 编译器，或者 CMake 等构建系统。
- 对目标三元组有基本的了解。
- `zip` 工具。

### 构建静态库

为你想要支持的每个平台将库编译为静态库。每次构建都会生成一个 `.a` 文件。

以下命令构建一个 C++ 库：
```bash
# macOS x86_64
clang++ -c -arch x86_64 -o mylib_macos_x86.o mylib.cpp
ar rcs libMyLib-macos-x86_64.a mylib_macos_x86.o

# macOS ARM64
clang++ -c -arch arm64 -o mylib_macos_arm.o mylib.cpp
ar rcs libMyLib-macos-arm64.a mylib_macos_arm.o

# Linux x86_64 (using cross-compilation or Docker)
x86_64-linux-gnu-g++ -c -o mylib_linux_x86.o mylib.cpp
ar rcs libMyLib-linux-x86_64.a mylib_linux_x86.o
```
### 创建 bundle 目录结构

创建一个扩展名为 `.artifactbundle` 的目录。在其中添加一个用于存放库的目录，以及一个用于存放头文件和模块映射的目录：
```bash
mkdir -p MyLibrary.artifactbundle/mylib
mkdir -p MyLibrary.artifactbundle/include
```
完成所有步骤后，bundle 的结构如下：
```
MyLibrary.artifactbundle/
├── info.json
├── mylib/
│   ├── libMyLib-macos-x86_64.a
│   ├── libMyLib-macos-arm64.a
│   ├── libMyLib-linux-x86_64.a
│   └── libMyLib-linux-arm64.a
└── include/
    ├── MyLibrary.h
    └── module.modulemap
```
### 复制特定于平台的库

将每个编译好的库复制到 `mylib` 目录中。为每个文件起一个能标识其平台和架构的名称：
```bash
cp build/macos-x86_64/libmylib.a MyLibrary.artifactbundle/mylib/libMyLib-macos-x86_64.a
cp build/macos-arm64/libmylib.a MyLibrary.artifactbundle/mylib/libMyLib-macos-arm64.a
cp build/linux-x86_64/libmylib.a MyLibrary.artifactbundle/mylib/libMyLib-linux-x86_64.a
cp build/linux-arm64/libmylib.a MyLibrary.artifactbundle/mylib/libMyLib-linux-arm64.a
```
### 添加头文件和模块映射

复制你的 C 或 C++ 头文件。然后创建一个模块映射，将这些头文件公开给 Swift：
```bash
cp include/MyLibrary.h MyLibrary.artifactbundle/include/

cat > MyLibrary.artifactbundle/include/module.modulemap << 'EOF'
module MyLibrary {
    header "MyLibrary.h"
    export *
}
EOF
```
模块名就是 Swift 代码在 `import` 中使用的名称。如果你的头文件名称不同，请调整 `header` 这一行。

要了解模块映射可以表达什么，请阅读 <doc:ModuleMaps> 和 <doc:ModuleMapReference>。如果 Swift target 无法导入你的库，请阅读 <doc:DebuggingModuleMaps>。

### 创建 info.json 清单

`info.json` 文件位于 bundle 的根目录。它告诉 Swift 包管理器在每个平台上使用哪个二进制文件。
```bash
cat > MyLibrary.artifactbundle/info.json << 'EOF'
{
    "schemaVersion": "1.0",
    "artifacts": {
        "MyLibrary": {
            "type": "staticLibrary",
            "version": "1.0.0",
            "variants": [
                {
                    "path": "mylib/libMyLib-macos-x86_64.a",
                    "supportedTriples": ["x86_64-apple-macosx"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/module.modulemap"
                    }
                },
                {
                    "path": "mylib/libMyLib-macos-arm64.a",
                    "supportedTriples": ["arm64-apple-macosx"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/module.modulemap"
                    }
                },
                {
                    "path": "mylib/libMyLib-linux-x86_64.a",
                    "supportedTriples": ["x86_64-unknown-linux-gnu"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/module.modulemap"
                    }
                },
                {
                    "path": "mylib/libMyLib-linux-arm64.a",
                    "supportedTriples": ["aarch64-unknown-linux-gnu"],
                    "staticLibraryMetadata": {
                        "headerPaths": ["include"],
                        "moduleMapPath": "include/module.modulemap"
                    }
                }
            ]
        }
    }
}
EOF
```
请为每个变体都提供 `supportedTriples`。对于 `staticLibrary` 产物，Swift 包管理器永远不会选择省略了该字段的变体，而且也不会报告错误。完整的模式请阅读 <doc:ArtifactBundleReference>。

### 在本地试用 bundle

在归档 bundle 之前，先在一个包中测试它。`binaryTarget` 可以通过 `path` 参数指向 bundle 目录：
```swift
.binaryTarget(
    name: "MyLibrary",
    path: "MyLibrary.artifactbundle"
)
```
在清单中列出的每个平台上构建该包。

### 创建归档文件

在包含 bundle 的目录中运行 `zip`。将 `.artifactbundle` 目录放在归档文件的顶层：
```bash
zip -r MyLibrary.artifactbundle.zip MyLibrary.artifactbundle/
```
列出归档文件的内容以检查其结构：
```bash
unzip -l MyLibrary.artifactbundle.zip | head -n 20
```
前几个条目如下所示：
```
Archive:  MyLibrary.artifactbundle.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
        0  01-15-2025 10:30   MyLibrary.artifactbundle/
     1234  01-15-2025 10:30   MyLibrary.artifactbundle/info.json
        0  01-15-2025 10:30   MyLibrary.artifactbundle/mylib/
```
> Note: Swift 包管理器可以容忍多出一层目录。
> 如果归档文件只有一个顶层目录，并且其中包含 `.artifactbundle` 目录（例如 `build/MyLibrary.artifactbundle`），Swift 包管理器在解压归档文件时会去掉这层多余的目录。
> 不过，仍然请将 bundle 放在归档文件的顶层。
> 这种布局能与大多数工具兼容。

### 计算校验和

下载 bundle 的 `binaryTarget` 需要归档文件的 SHA-256 校验和。使用 `swift package compute-checksum` 计算它：
```bash
swift package compute-checksum MyLibrary.artifactbundle.zip
```
该命令会打印校验和：
```
a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2
```
### 发布归档文件

将归档文件上传到一个通过 HTTPS 提供访问的位置。本示例使用 `gh` 命令行工具创建一个附带该归档文件的 GitHub 发布版本：
```bash
gh release create v1.0.0 \
    --title "MyLibrary v1.0.0" \
    --notes "Initial release" \
    MyLibrary.artifactbundle.zip
```
你也可以在 GitHub 网页界面中创建发布版本并上传归档文件。

## 使用 artifact bundle

在 `Package.swift` 中声明一个二进制 target。为其提供归档文件的 URL 以及你计算出的校验和：
```swift
// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "MyApp",
    products: [
        .library(name: "MyApp", targets: ["MyApp"])
    ],
    targets: [
        .binaryTarget(
            name: "MyLibrary",
            url: "https://github.com/yourorg/mylib/releases/download/v1.0.0/MyLibrary.artifactbundle.zip",
            checksum: "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2"
        ),
        .target(
            name: "MyApp",
            dependencies: ["MyLibrary"]
        ),
    ]
)
```
在 Swift 代码中导入该模块：
```swift
import MyLibrary

func example() {
    let result = myLibraryFunction()
    print("Result: \(result)")
}
```
要进一步了解如何将二进制 target 添加为依赖，请阅读 <doc:AddingDependencies>。

## See Also

- <doc:ArtifactBundleReference>
- <doc:ModuleMaps>
- <doc:CreatingCLanguageTargets>

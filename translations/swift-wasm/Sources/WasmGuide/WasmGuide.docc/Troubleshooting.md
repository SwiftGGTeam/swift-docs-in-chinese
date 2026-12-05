# 故障排除

以下是你在 WebAssembly 中使用 Swift 时可能遇到的一些常见问题。

## 概述

如果你遇到的问题未在此列出，可以尝试在 [Swift 论坛](https://forums.swift.org)或其他社区渠道中搜索。

## `RuntimeError: memory access out of bounds`

如果你遇到这个错误，可能有以下几种原因：

### 1. 代码中存在无效的内存访问
使用 `UnsafePointer` 或其他不安全的结构时可能会发生这种情况。请检查你的代码中是否存在潜在的内存安全问题。

### 2. WASI reactor 初始化不正确
如果你的 Wasm 模块打算作为库（即“reactor”）使用，就需要由宿主正确地对其进行初始化。如果 WASI reactor ABI 有此要求，请确保你的宿主环境调用了 `_initialize` 函数。示例请参阅[导出函数](<doc:ImportingExportingFunctions>)指南。

### 3. 栈溢出
栈溢出也可能触发这个错误。你可以通过以下几种方式解决：
- **避免深度递归**：如果可能，重构代码，改用迭代的方式。
- **增大栈大小**：你可以通过链接器选项增大栈大小。
  ```bash
  swift build --swift-sdk <SDK_ID> -Xlinker -z -Xlinker stack-size=131072
  ```

## `fatal error: 'stdlib.h' file not found`

这个错误表示编译器找不到目标平台所需的 C 标准库头文件。请确保在 `swift build` 中使用了 `--swift-sdk <SDK_ID>` 标志，以便为交叉编译正确配置编译器。

## `error: missing external dependency ...`

如果你试图直接调用 `swiftc`，就可能会遇到这个错误。目前，WebAssembly Swift SDK 要求你使用 Swift 包管理器进行构建。请改用 `swift build --swift-sdk <SDK_ID>` 命令。

# 调试

调试是开发过程中至关重要的一环。随着官方工具链提供了更加集成的工具，调试 WebAssembly 模块也变得更加顺畅。

## 概述

这些工具基于 DWARF，因此请确保在构建应用时启用了调试信息（这是 `swift build` 的默认行为）。

## LLDB 与 WasmKit

在 Swift `main` 开发快照中，工具链增强了对 WebAssembly 调试的支持。工具链捆绑了 `WasmKit`（一个能够执行 Wasm 模块的运行时）以及一个支持 WebAssembly 的 LLDB。

`WasmKit` 通过 GDB 远程协议提供调试能力。这让你可以使用 `main` 快照工具链中捆绑的 LLDB 版本连接到正在运行的 `WasmKit` 进程，进行深入的命令行调试。

在 `main` 快照工具链下使用 [VS Code 的 Swift 扩展](https://marketplace.visualstudio.com/items?itemName=swiftlang.swift-vscode)时，你可以获得更加集成的体验：

- **单步执行代码**：直接在 IDE 中设置断点并单步执行 Swift 代码。
- **检查状态**：查看变量、回溯以及应用的当前状态。

## 在 JavaScript 环境中调试

如果你调试的 WebAssembly 应用运行在 JavaScript 环境（浏览器或 Node.js）中，请参阅 [JavaScriptKit 调试文档](https://swiftpackageindex.com/swiftwasm/javascriptkit/documentation/javascriptkit/debugging)，详细了解如何使用浏览器开发者工具以及其他 JS 专用的调试工具。

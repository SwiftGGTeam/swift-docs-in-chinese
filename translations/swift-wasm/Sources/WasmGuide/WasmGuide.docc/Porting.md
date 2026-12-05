# 从其他平台移植代码

通过检查该平台可用的库和 API，让你的代码跨平台并与 WebAssembly 兼容。

## 概述

在目前已标准化、并被浏览器和其他宿主广泛支持的形式中，WebAssembly 是一种 32 位架构。从其他平台移植代码时，你必须考虑到这一点，因为在为 Wasm 构建时，`Int` 类型是有符号 32 位整数，`UInt` 是无符号 32 位整数。你需要审查那些将 64 位整数转换为 `Int` 或 `UInt` 的代码路径，而充分的跨平台测试覆盖会对此有所帮助。

此外，标准 C 库和 Swift 核心库所暴露的 API 也存在差异，我们将在接下来的几个小节中讨论。

## `WASILibc` 模块

将现有项目从其他平台移植到 Wasm 时，你可能会遇到直接导入平台特定 [C 库](https://en.wikipedia.org/wiki/C_standard_library)模块的代码。在 Linux 上它看起来像 `import Glibc`，在 Apple 平台上则是 `import Darwin`。幸运的是，在 Swift for Wasm 中，大多数标准 C 库 API 都是可用的，你只需使用 `import WASILibc` 即可访问它们。你很可能还想保持与其他平台的兼容性，因此你的导入语句看起来会是这样：

```swift
#if canImport(Darwin)
import Darwin
#elseif canImport(Glibc)
import Glibc
#elseif canImport(WASILibc)
import WASILibc
#endif
```

### 限制

WebAssembly 和 [WASI](https://wasi.dev/) 提供的是一个受限的环境。例如，多线程是一项实验性特性，仅在 `main` 分支的开发快照中受支持。移植代码时请注意这些限制，它们也会影响 Swift Foundation 库所能支持的内容。

## Swift Foundation 与 Dispatch

[Foundation 核心库](https://swift.org/core-libraries/#foundation)在 Wasm 中可用，但功能有限。主要原因是 [Dispatch 核心库](https://swift.org/core-libraries/#libdispatch)不可用，因为它严重依赖多线程支持，而多线程在 Swift for WebAssembly 中仍处于实验阶段。许多 Foundation API 在底层依赖 Dispatch 的存在。另有少数类型在浏览器中不可用，或者在 WASI 宿主中尚未标准化（例如对套接字和底层网络的支持），因此不得不将其禁用。所以，以下类型在 Wasm 版 Foundation 中缺失：

| 类型或模块 | 状态 |
|----------------|--------|
| `FoundationNetworking` | ❌ 不可用 |
| `FileManager` | ✅ 6.0 起可用 |
| `Host` | ✅ 6.0 起部分可用 |
| `Notification` | ✅ 6.0 起可用 |
| `NotificationQueue` | ❌ 不可用 |
| `NSKeyedArchiver` | ✅ 6.0 起可用 |
| `NSKeyedArchiverHelpers` | ✅ 6.0 起可用 |
| `NSKeyedCoderOldStyleArray` | ✅ 6.0 起可用 |
| `NSKeyedUnarchiver` | ✅ 6.0 起可用 |
| `NSNotification` | ✅ 6.0 起可用 |
| `NSSpecialValue` | ✅ 6.0 起可用 |
| `Port` | ✅ 6.0 起可用 |
| `PortMessage` | ✅ 6.0 起可用 |
| `Process` | ❌ 不可用。可以考虑使用 Swift 6.2 中提供的新 `Subprocess` 库。 |
| `ProcessInfo` | ✅ 5.7 起部分可用 |
| `PropertyListEncoder` | ✅ 6.0 起可用 |
| `RunLoop` | ❌ 不可用 |
| `Stream` | ✅ 6.0 起部分可用 |
| `SocketPort` | ❌ 不可用 |
| `Thread` | ✅ 在 `main` 开发快照中可用 |
| `Timer` | ❌ 不可用 |
| `UserDefaults` | ✅ 6.0 起可用 |


## Swift Testing

新的 [Swift Testing](https://developer.apple.com/documentation/testing) 库是为 Wasm 项目编写测试的推荐方式。它所有的跨平台 API 都可以在 WebAssembly 上使用，为验证代码提供了一种现代且富有表现力的方式。

## XCTest

[swift-corelibs-xctest 项目](https://github.com/swiftlang/swift-corelibs-xctest)可在 WebAssembly 平台上使用，你可以用它为 Wasm 项目编写测试。

以 Wasm 为目标时，以下 XCTest 功能不可用：

| API | 状态 |
|----------------|--------|
| `XCTestExpectation` | ❌ 不可用 |
| `XCTNSPredicateExpectation` | ❌ 不可用 |
| `XCTNSNotificationExpectation` | ❌ 不可用 |
| `XCTWaiter` | ❌ 不可用 |
| `XCTest.perform` | ❌ 不可用 |
| `XCTest.run` | ❌ 不可用 |

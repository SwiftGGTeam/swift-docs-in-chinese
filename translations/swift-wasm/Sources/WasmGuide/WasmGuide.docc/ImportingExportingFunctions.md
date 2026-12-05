# 导入和导出函数

WebAssembly 模块经常需要与其宿主环境交互。本指南以 `WasmKit` 作为宿主应用，演示如何构建一个 Swift 客体模块，它既向宿主导出函数，也从宿主导入函数。

## 概述

这个过程涉及两个 Swift 包：
1.  **客体（Guest）**：在虚拟机内部运行的 WebAssembly 模块。
2.  **宿主（Host）**：加载并执行客体模块的应用。

## 1. 客体模块

首先，为客体模块创建一个 Swift 包。这个模块将会：
-   **导出**一个可供宿主调用的 `add` 函数。
-   从宿主**导入**一个 `print_result` 函数，用来显示结果。

**客体的 `Package.swift`**：
启用 `Extern` 实验性特性，以便使用 `@_extern` 特性。
```swift
// swift-tools-version:6.2
import PackageDescription

let package = Package(
    name: "Guest",
    products: [
        .library(name: "Guest", targets: ["Guest"]),
    ],
    targets: [
        .target(
            name: "Guest",
            swiftSettings: [
                .enableExperimentalFeature("Extern")
            ]
        ),
    ]
)
```

**客体的源代码（`Sources/Guest/Guest.swift`）**：

导入的函数必须同时标注 `@_extern(c, ...)` 和 `@_extern(wasm, ...)`。`@_extern(c, ...)` 确保使用 C 调用约定，从而使 Wasm 导入具有预期的签名。`@_extern(wasm, ...)` 将其声明为来自宿主模块的 Wasm 导入。

在 Swift 6.3 及更高版本（包括开发快照）中，你可以使用 `@c` 特性（[SE-0495](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0495-cdecl.md)）进行导出：

```swift
// 1. Import a function from the host
@_extern(c, "print_result")
@_extern(wasm, module: "host", name: "print_result")
func print_result(_ value: Int32)

// 2. Export a function to the host
@_expose(wasm, "add_and_print")
@c
public func addAndPrint(_ lhs: Int32, _ rhs: Int32) -> Int32 {
    let result = lhs + rhs
    // Call the imported host function
    print_result(result)
    return result
}
```

在更早的 Swift 版本中，请改用 `@_cdecl`：

```swift
// 1. Import a function from the host
@_extern(c, "print_result")
@_extern(wasm, module: "host", name: "print_result")
func print_result(_ value: Int32)

// 2. Export a function to the host
@_expose(wasm, "add_and_print")
@_cdecl("add_and_print")
public func addAndPrint(_ lhs: Int32, _ rhs: Int32) -> Int32 {
    let result = lhs + rhs
    // Call the imported host function
    print_result(result)
    return result
}
```

## 2. 构建客体

使用 WebAssembly Swift SDK 编译客体包。

```bash
# In the root directory of your guest package
swift build --swift-sdk <YOUR_WASM_SDK_ID>
```
Swift 包管理器会在 `.build/wasm32-unknown-wasi/debug/Guest.wasm` 生成一个 `.wasm` 文件。将它复制到一个已知的位置：
```bash
cp .build/wasm32-unknown-wasi/debug/Guest.wasm guest.wasm
```

## 3. 宿主应用（WasmKit）

现在，创建用来执行客体模块的宿主应用。

**宿主的 `Package.swift`**：
添加 `WasmKit` 和 `WasmKitWASI` 作为依赖。

```swift
// swift-tools-version:6.2
import PackageDescription

let package = Package(
    name: "Host",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(url: "https://github.com/swiftwasm/WasmKit.git", from: "0.2.0"),
    ],
    targets: [
        .executableTarget(name: "Host", dependencies: [
            .product(name: "WasmKit", package: "WasmKit"),
            .product(name: "WasmKitWASI", package: "WasmKit"),
        ]),
    ]
)
```

**宿主的源代码（`Sources/Host/Host.swift`）**：

```swift
import WasmKit
import WasmKitWASI
import Foundation

@main
struct Host {
    static func main() throws {
        let wasmBinary = try Data(contentsOf: URL(fileURLWithPath: "path/to/your/guest.wasm"))

        let engine = Engine()
        let store = Store(engine: engine)
        let module = try parseWasm(bytes: Array(wasmBinary))

        // 1. Define the host function to provide to the guest
        let printResult = Function(store: store, parameters: [.i32]) { _, args in
            let value = args[0]
            print("[Host] The result is: \(value)")
            return []
        }

        // 2. Set up WASI and instantiate the module
        var imports = Imports()
        let wasi = try WASIBridgeToHost()
        wasi.link(to: &imports, store: store)
        imports.define(module: "host", name: "print_result", printResult)

        let instance = try module.instantiate(store: store, imports: imports)

        // Initialize the reactor (library) instance
        try wasi.initialize(instance)

        // 3. Call the exported function from the guest
        let addAndPrint = instance.exports[function: "add_and_print"]!
        _ = try addAndPrint([.i32(42), .i32(3)])
    }
}
```

## 4. 运行宿主

运行宿主应用，看看两者实际是如何交互的。

```bash
# In the root directory of your host package
swift run
# Expected output: [Host] The result is: i32(45)
```

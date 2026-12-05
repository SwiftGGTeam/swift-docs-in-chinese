# 测试

Swift for WebAssembly 同时支持使用 `swift-testing` 和 `XCTest` 编写测试套件。你的项目需要有一个配置了测试 target 的 `Package.swift` 包清单。

## 在 JavaScript 环境中测试

如果你构建的 Wasm 应用运行在 JavaScript 环境（浏览器或 Node.js）中，你可以使用 JavaScriptKit 的测试工具直接在这些环境中运行测试。关于如何在 JavaScript 环境中设置和运行测试的详细信息，请参阅 [JavaScriptKit 测试文档](https://swiftpackageindex.com/swiftwasm/javascriptkit/documentation/javascriptkit/testing)。

## 使用 WASI 进行独立测试

如果你更希望在不依赖 JavaScript 的独立环境中运行测试，可以按下文所述使用 WasmKit。

确保你的 `Package.swift` 配置了测试 target。例如：

注意，只有 Swift 工具链的开发快照才支持对 WebAssembly target 使用 `swift test`。在 Swift 6.2 中，构建测试和运行测试是两个独立的步骤。不过在构建好测试之后，你可以使用兼容 WASI 的宿主（例如 [WasmKit](https://github.com/swiftwasm/WasmKit)）来运行测试包。

确保你在 `Package.swift` 中定义了 `.testTarget`：

```swift
targets: [
    .target(name: "Example"),
    .testTarget(name: "ExampleTests", dependencies: ["Example"]),
]
```

## 运行测试套件

### Swift 开发快照

在 Swift 开发快照中，完全支持运行 `swift test --swift-sdk <wasm_swift_sdk_id>`。如果你安装了 `jq`，可以运行以下命令来自动计算 Swift SDK ID：

```
swift test --swift-sdk "$(swiftc -print-target-info | jq -r '.swiftCompilerTag')_wasm"
```

### Swift 6.2

在 Swift 6.2 中，`swift test` 并不知道你想使用哪种 WebAssembly 环境来运行测试；构建测试和运行测试是两个独立的步骤。要为 WebAssembly 构建测试，请使用以下命令：

```sh
swift build --swift-sdk wasm32-unknown-wasi --build-tests
```

构建好测试之后，你可以使用符合 [WASI](https://wasi.dev/) 标准的 WebAssembly 运行时（例如 [WasmKit](https://github.com/swiftwasm/WasmKit)）来运行它们。从 Swift 6.2 开始，swift.org 上分发的 Linux 和 macOS 版 Swift 工具链都包含了 WasmKit。例如，要使用 WasmKit 运行测试，请使用以下命令（将 `{YOURPACKAGE}` 替换为你的包名）：

```sh
wasmkit run .build/debug/{YOURPACKAGE}PackageTests.wasm --testing-library swift-testing
```

大多数 WebAssembly 运行时会把尾随参数转发给 WebAssembly 程序，因此你可以传入测试库的命令行选项。例如，要列出所有测试并按名称筛选，请使用以下命令：

```sh
wasmkit run .build/debug/{YOURPACKAGE}PackageTests.wasm list --testing-library swift-testing
wasmkit run .build/debug/{YOURPACKAGE}PackageTests.wasm --testing-library swift-testing --filter "FoodTruckTests.foodTruckExists"
```

### 代码覆盖率

使用工具链的开发快照时，你还可以为测试套件生成代码覆盖率报告（Swift 6.2 不支持）。为此，你需要使用 `--enable-code-coverage` 标志和链接器选项 `-Xlinker -lwasi-emulated-getpid` 来构建测试套件：

```sh
$ swift build --build-tests --swift-sdk $SWIFT_SDK_ID --enable-code-coverage -Xlinker -lwasi-emulated-getpid
```

构建好测试套件之后，你可以按上文所述用 `wasmkit` 运行它。原始覆盖率数据会存储在当前目录下的 `default.profraw` 文件中。你可以使用 `llvm-profdata` 和 `llvm-cov` 工具生成人类可读的报告：

```sh
$ wasmkit run --dir . .build/wasm32-unknown-wasip1/debug/ExamplePackageTests.wasm
$ llvm-profdata merge default.profraw -o default.profdata
$ llvm-cov show .build/wasm32-unknown-wasip1/debug/ExamplePackageTests.wasm -instr-profile=default.profdata
# or generate an HTML report
$ llvm-cov show .build/wasm32-unknown-wasip1/debug/ExamplePackageTests.wasm -instr-profile=default.profdata --format=html -o coverage
$ open coverage/index.html
```

![](coverage-support.png)

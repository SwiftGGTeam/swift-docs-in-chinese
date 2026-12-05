# 多线程

虽然 Swift for WebAssembly 开箱即可使用 Swift 并发，但它默认是单线程的。阅读本文，了解与多线程相关的特殊注意事项。

## 在 WebAssembly 中使用线程

虽然 WebAssembly 规范定义了[原子操作](https://github.com/WebAssembly/threads)，但并没有定义创建线程的方式。这意味着 WebAssembly 模块无法自行创建线程，必须由宿主环境提供创建线程并在其上运行 WebAssembly 模块的方式。

### [`wasi-threads`](https://github.com/WebAssembly/wasi-threads) 提案

`wasi-threads` 特性仅在 `wasm32-unknown-wasip1-threads` 目标三元组中可用，它与 `wasm32-unknown-wasip1` 目标三元组是明确区分开的。

`wasm32-unknown-wasip1-threads` 目标三元组仅在 WebAssembly Swift SDK 的开发快照中提供。

你可以通过 `swift run` 并向其传递 `--swift-sdk` 选项，使用 WasmKit 运行时来运行以 `wasm32-unknown-wasip1-threads` target 构建的 WebAssembly 程序。

```console
# Install a Swift SDK that supports threads (replace URL with the latest available release from swift.org/install)
$ swift sdk install https://github.com/swiftwasm/swift/releases/download/swift-wasm-DEVELOPMENT-SNAPSHOT-YYYY-MM-DD-a/swift-wasm-DEVELOPMENT-SNAPSHOT-YYYY-MM-DD-a-wasm32-unknown-wasip1-threads.artifactbundle.zip --checksum <swift_sdk_checksum>

# Run using the installed Swift SDK
$ swift run --swift-sdk "$(swiftc -print-target-info | jq -r '.swiftCompilerTag')_wasm-threads"
```

### `WebWorkerTaskExecutor`——浏览器中的多线程

针对浏览器的使用场景，JavaScriptKit 提供了 `WebWorkerTaskExecutor`，它是一个在 Web Worker 中运行任务的 [`TaskExecutor`](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0417-task-executor-preference.md) 实现。这让你可以在共享同一内存空间的 Web Worker 中并发地运行 Swift 代码。

当你使用 `wasm32-unknown-wasip1-threads` target，并使用 [`SharedArrayBuffer`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/SharedArrayBuffer) 在已实例化的 Wasm 线程之间共享 Wasm 线性内存时，就可以使用此功能。

更多详情请参阅以下链接：

- [Add `WebWorkerTaskExecutor` · Pull Request #256 · swiftwasm/JavaScriptKit](https://github.com/swiftwasm/JavaScriptKit/pull/256)
- [JavaScriptKit/Examples/Multithreading at main · swiftwasm/JavaScriptKit](https://github.com/swiftwasm/JavaScriptKit/tree/main/Examples/Multithreading)
- [WebWorkerTaskExecutor | Documentation](https://swiftpackageindex.com/swiftwasm/javascriptkit/main/documentation/javascripteventloop/webworkertaskexecutor)

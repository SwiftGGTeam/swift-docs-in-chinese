# 并发

在 macOS、iOS 和 Linux 上，默认使用基于 `libdispatch` 的执行器，但在单线程的 WebAssembly 环境中并不支持 `libdispatch`。不过，Swift for Wasm 中仍然提供了两种全局任务执行器。

## 概述

如果你需要多线程支持，更多详情请参阅[多线程指南](<doc:Multithreading>)。

## 协作式任务执行器

`Cooperative Task Executor` 是面向 Wasm 时的默认任务执行器。它是一个简单的单线程协作式任务执行器，实现于 [Swift 并发库](https://github.com/swiftlang/swift/blob/0c67ce64874d83b2d4f8d73b899ee58f2a75527f/stdlib/public/Concurrency/CooperativeGlobalExecutor.inc)中。如果你不熟悉并发编程语境下“协作式”（Cooperative）这一术语，请参阅[它的定义了解更多详情](https://en.wikipedia.org/wiki/Cooperative_multitasking)。

这个执行器有一个*事件循环*，它会不断分派任务，直到没有更多任务入队，并在所有任务分派完毕后立即退出。注意，这个执行器在执行期间不会把控制权让给宿主环境，因此宿主的任何异步操作都无法回调到 Wasm 的执行中。

这个执行器适用于 WASI 命令行工具，或与宿主无关的独立应用。

下面是一个示例，你可以通过 `swift run --swift-sdk "$(swiftc -print-target-info | jq -r '.swiftCompilerTag')_wasm"` 在命令行中运行它：

```swift
@main
struct Main {
    static func main() async throws {
        print("Sleeping for 1 second... 😴")
        try await Task.sleep(nanoseconds: 1_000_000_000)
        print("Wake up! 😁")
    }
}
```

## 基于 JavaScript 事件循环的任务执行器

`JavaScript Event Loop-based Task Executor` 是一个与 JavaScript 事件循环协作的任务执行器。它由 [`JavaScriptKit`](https://github.com/swiftwasm/JavaScriptKit) 提供，你需要调用预定义的 `JavaScriptEventLoop.installGlobalExecutor()` 函数来显式激活它（详见下文）。

这个执行器也有自己的*事件循环*，它会不断分派任务，直到没有更多任务被同步入队。在所有待处理任务分派完毕后，它会把控制权让给 JavaScript 一侧，这样 JavaScript 程序就可以回调到正在执行的 Wasm 模块。当某个任务被来自 JavaScript 的回调恢复后，执行器会在下一个微任务时机重新启动它的事件循环。

要启用这个执行器，你需要使用 `JavaScriptEventLoop` 模块，它是 `JavaScriptKit` 包的一部分。

1. 确保你已在 `Package.swift` 中添加了 `JavaScriptKit` 依赖
2. 为使用这个执行器的 target 添加 `JavaScriptEventLoop` 依赖

```swift
.product(name: "JavaScriptEventLoop", package: "JavaScriptKit"),
```
3. 导入 `JavaScriptEventLoop`，并在创建任何任务之前调用 `JavaScriptEventLoop.installGlobalExecutor()`，以激活这个执行器来代替默认的协作式执行器。

这个执行器只能在 JavaScript 宿主环境中使用。

更多详情另请参阅 [`JavaScriptKit` 文档](https://github.com/swiftwasm/JavaScriptKit/#asyncawait)。

```swift
import JavaScriptEventLoop
import JavaScriptKit

JavaScriptEventLoop.installGlobalExecutor()

let document = JSObject.global.document
var asyncButtonElement = document.createElement("button")
_ = document.body.appendChild(asyncButtonElement)

asyncButtonElement.innerText = "Fetch Zen"
func printZen() async throws {
    let fetch = JSObject.global.fetch.function!
    let response = try await JSPromise(fetch("https://api.github.com/zen").object!)!.value
    let text = try await JSPromise(response.text().object!)!.value
    print(text)
}
asyncButtonElement.onclick = .object(JSClosure { _ in
    Task {
        do {
            try await printZen()
        } catch {
            print(error)
        }
    }

    return .undefined
})
```

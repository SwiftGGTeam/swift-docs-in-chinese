# 从 `@isolated(any)` 函数类型转换为同步函数类型（ConversionFromIsolatedAnyToSynchronous）

## 概述

类型为 `@isolated(any)` 的函数值会动态地携带它的 actor 隔离。从一个与其隔离不同的上下文中调用这样的函数，需要跳转到该函数的 actor 上，而这只能在异步上下文中完成。因此，`@isolated(any)` 函数值不能被转换为同步的、非 `@isolated(any)` 的函数类型。

```swift
@MainActor func updateUI() { /* ... */ }

func runInBackground(_ work: @escaping @Sendable () -> ()) {
  DispatchQueue.global().async { work() }
}

func schedule(_ work: @escaping @isolated(any) @Sendable () -> ()) {
  runInBackground(work) // warning: converting @isolated(any) function of type '@isolated(any) @Sendable () -> ()' to synchronous function type '@Sendable () -> ()' is not allowed
}

schedule(updateUI)
```

在这个例子中，`updateUI()` 会在后台线程上运行，而不是在主 actor 上运行，这可能导致数据竞争。

这种转换目前会被诊断为警告，在未来的 Swift 语言模式中将变为错误。如果想现在就选择将其视为错误，请传入 `-Werror ConversionFromIsolatedAnyToSynchronous`。

要解决这条诊断，请将函数值转换为 `async` 函数类型并在调用该函数时使用 `await`；或者，如果不需要 `@isolated(any)` 特性，就将它从源类型中移除。

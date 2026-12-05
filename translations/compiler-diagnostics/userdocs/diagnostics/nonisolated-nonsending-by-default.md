# 默认 nonisolated(nonsending)（NonisolatedNonsendingByDefault）

默认在调用者的 actor 上运行非隔离的异步函数。


## 概述

在这项特性之前，非隔离的异步函数*从不*在 actor 的执行器上运行，而是切换到全局通用执行器上。这样设计的动机是：通过切换离开 actor 来运行非隔离的异步函数，避免对 actor 造成不必要的串行化和争用。但这确实带来了一些不良后果：
1. `nonisolated` 难以理解
2. 难以表达在调用者的 actor 上运行的异步函数
3. 很容易写出无效的异步 API
4. 难以编写高阶异步 API

Swift 6.2 引入的 `-enable-upcoming-feature NonisolatedNonsendingByDefault` 改变了非隔离异步函数的执行语义，使其默认总是在调用者的 actor 上运行。你可以添加新的 `@concurrent` 特性，来指定某个函数必须*总是*切换离开 actor 来运行。
```swift
struct S: Sendable {
  func performSync() {}

  // `nonisolated(nonsending)` is the default
  func performAsync() async {}

  @concurrent
  func alwaysSwitch() async {}
}

actor MyActor {
  let s: Sendable

  func call() async {
    s.performSync() // runs on actor's executor

    await s.performAsync() // runs on actor's executor

    s.alwaysSwitch() // switches to global generic executor
  }
}
```

在启用这项即将推出的特性之前，也可以使用 `nonisolated(nonsending)` 修饰符，让函数在调用者的 actor 上运行。要实现与上面相同的语义，这里的 `S` 应改写为：
```swift
struct S: Sendable {
  func performSync() {}

  nonisolated(nonsending)
  func performAsync() async {}

  // `@concurrent` is the default
  func alwaysSwitch() async {}
}
```


## 迁移

```sh
-enable-upcoming-feature NonisolatedNonsendingByDefault:migrate
```

为 `NonisolatedNonsendingByDefault` 启用迁移后，会添加修复建议，通过为所有现有的非隔离异步函数和闭包添加 `@concurrent`，来尽量保持当前的异步语义。


## See Also

- [SE-0461：默认在调用者的 actor 上运行非隔离的异步函数](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0461-async-function-isolation.md)


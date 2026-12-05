# 从同步的非隔离上下文中调用 actor 隔离的方法（ActorIsolatedCall）

## 概述

从 actor 外部访问 actor 隔离的状态，可能会导致程序中出现数据竞争。要解决这个错误，请在 actor 上调用 actor 隔离的函数。

从 actor 外部调用 actor 隔离的方法必须以异步方式进行。否则，对 actor 状态的访问可能会并发发生，从而导致数据竞争。这些规则同样适用于主 actor 这样的全局 actor。

例如：

```swift
@MainActor
class MyModel {
  func update() { ... }
}

func runUpdate(model: MyModel) {
  model.update()
}
```

构建上面的代码会产生一个错误，指出从 actor 外部调用了隔离到主 actor 的方法：

```
| func runUpdate(model: MyModel) {
|   model.update()
|         `- error: call to main actor-isolated instance method 'update()' in a synchronous nonisolated context
| }
```

`runUpdate` 函数没有指定任何 actor 隔离，因此它默认是 `nonisolated` 的。`nonisolated` 方法可以从任何并发域中调用。为了防止数据竞争，`nonisolated` 方法不能在其实现中访问 actor 隔离的状态。如果 `runUpdate` 在主 actor 之外被调用，那么调用 `model.update()` 可能会与另一个运行在主 actor 上的任务同时修改主 actor 的状态。

要解决这个错误，`runUpdate` 必须确保对 `model.update()` 的调用发生在主 actor 上。一种方法是为 `runUpdate` 函数添加主 actor 隔离：

```swift
@MainActor
func runUpdate(model: MyModel) {
  model.update()
}
```

或者，如果 `runUpdate` 函数本来就是要从任意并发上下文中调用的，那就创建一个隔离到主 actor 的任务来调用 `model.update()`：

```swift
func runUpdate(model: MyModel) {
  Task { @MainActor in
    model.update()
  }
}
```

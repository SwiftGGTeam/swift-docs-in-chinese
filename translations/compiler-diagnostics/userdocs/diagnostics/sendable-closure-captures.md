# `@Sendable` 闭包中的捕获（SendableClosureCaptures）

## 概述

`@Sendable` 闭包可能会被多次并发调用，因此它所捕获的任何值也必须能够安全地被并发访问。为了防止数据竞争，编译器禁止在 `@Sendable` 闭包中捕获可变值。

例如：

```swift
func callConcurrently(
  _ closure: @escaping @Sendable () -> Void
) { ... }

func capture() {
  var result = 0
  result += 1

  callConcurrently {
    print(result)
  }
}
```

编译器会对在 `@Sendable` 闭包中捕获 `result` 报告诊断：

```
|   callConcurrently {
|     print(result)
|           `- error: reference to captured var 'result' in concurrently-executing code
|   }
| }
```

由于该闭包被标记为 `@Sendable`，`callConcurrently` 的实现可以多次并发地调用 `closure`。例如，任务组中的多个子任务可以并发地调用 `closure`：

```swift
func callConcurrently(
  _ closure: @escaping @Sendable () -> Void
) {
  Task {
    await withDiscardingTaskGroup { group in
      for _ in 0..<10 {
        group.addTask {
          closure()
        }
      }
    }
  }
}
```

如果被捕获值的类型是 `Sendable` 的，并且闭包只需要该变量在捕获时刻的值，可以通过在闭包的捕获列表中显式地按值捕获该变量来解决这个错误：

```swift
func capture() {
  var result = 0
  result += 1

  callConcurrently { [result] in
    print(result)
  }
}
```

这种策略不适用于非 `Sendable` 类型的捕获。考虑下面的例子：

```swift
class MyModel {
  func log() { ... }
}

func capture(model: MyModel) async {
  callConcurrently {
    model.log()
  }
}
```

编译器会对在 `@Sendable` 闭包中捕获 `model` 报告诊断：

```
| func capture(model: MyModel) async {
|   callConcurrently {
|     model.log()
|     `- error: capture of 'model' with non-Sendable type 'MyModel' in a '@Sendable' closure
|   }
| }
```

如果一个带有可变状态的类型可能被并发引用，但对可变状态的所有访问都发生在主 actor 上，那么可以将该类型隔离到主 actor，并将不访问可变状态的方法标记为 `nonisolated`：

```swift
@MainActor
class MyModel {
  nonisolated func log() { ... }
}

func capture(model: MyModel) async {
  callConcurrently {
    model.log()
  }
}
```

编译器会保证 `log` 的实现不会访问任何主 actor 的状态。

如果你手动确保了数据竞争安全，例如使用了外部同步机制，可以使用 `nonisolated(unsafe)` 来选择退出并发检查：

```swift
class MyModel {
  func log() { ... }
}

func capture(model: MyModel) async {
  nonisolated(unsafe) let model = model
  callConcurrently {
    model.log()
  }
}
```

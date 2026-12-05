# 发送闭包有引发数据竞争的风险（SendingClosureRisksDataRace）

## 概述

在并发任务之间共享可变状态，可能会导致程序中出现数据竞争。要解决这个错误，请确保同一时间只在一个任务中访问可变状态。

如果一个类型不遵循 `Sendable`，编译器会强制要求该类型的每个实例在同一时间只被一个并发域访问。如果某个值也可以从原来的并发域访问，编译器还会阻止你在被发送到另一个并发域的闭包中捕获该值。

例如：

```swift
class MyModel {
  var count: Int = 0

  func perform() {
    Task {
      self.update()
    }
  }

  func update() { count += 1 }
}
```

编译器会对在任务闭包中捕获 `self` 报告诊断：

```
| class MyModel {
|   func perform() {
|     Task {
|     `- error: passing closure as a 'sending' parameter risks causing data races between code in the current task and concurrent execution of the closure
|       self.update()
|            `- note: closure captures 'self' which is accessible to code in the current task
|     }
|   }
```

这段代码是无效的，因为调用 `perform()` 的任务与调用 `update()` 的任务是并发运行的。`MyModel` 类型不遵循 `Sendable`，并且它有未受保护的可变状态，两个并发任务可能会同时访问这些状态。

为了消除数据竞争的风险，所有可以访问 `MyModel` 实例的任务都必须串行化。最简单的实现方式是将 `MyModel` 隔离到一个全局 actor，例如主 actor：

```swift
@MainActor
class MyModel {
  func perform() {
    Task {
      self.update()
    }
  }

  func update() { ... }
}
```

这样就解决了数据竞争，因为可以访问 `MyModel` 值的两个任务都必须切换到主 actor 才能访问它的状态和方法。

解决该错误的另一种方法，是确保同一时间只有一个任务能访问 `MyModel` 值。例如：

```swift
class MyModel {
  static func perform(model: sending MyModel) {
    Task {
      model.update()
    }
  }

  func update() { ... }
}
```

这段代码不会发生数据竞争，因为 `perform` 的调用方在调用之后无法再次访问 `model` 参数。`sending` 参数修饰符表示该函数的实现会将这个值发送到另一个并发域，因此在调用方中继续访问该值已不再安全。这确保了同一时间只有一个任务能访问该值。

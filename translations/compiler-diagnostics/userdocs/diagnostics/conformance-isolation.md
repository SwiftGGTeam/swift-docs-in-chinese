# 跨入 actor 隔离代码的协议遵循（ConformanceIsolation）

## 概述

跨入 actor 隔离代码的协议遵循可能会导致程序中出现数据竞争。要解决这个错误，请确保对隔离状态的访问始终在 actor 内部进行。

当一个类型遵循某个协议时，任何泛型代码都可以通过该协议对这个类型执行操作。如果该类型用来满足协议要求的操作是 actor 隔离的，就可能产生一条诊断，指出该遵循跨入了 actor 隔离的代码。例如：

```swift
protocol P {
  func f()
}

@MainActor
struct MyData: P {
  func f() { }
}
```

这段代码会产生类似下面的错误：

```swift
@MainActor
struct MyData: P {
            // |- error: conformance of 'MyData' to protocol 'P' crosses into main actor-isolated code and can cause data races
            // |- note: isolate this conformance to the main actor with '@MainActor'
            // `- note: turn data races into runtime errors with '@preconcurrency'
  func f() { }
    // |- note: main actor-isolated instance method 'f()' cannot satisfy nonisolated requirement
    // `- note: mark instance method 'f()' 'nonisolated'
}
```

正如注释所指出的，有几种方法可以解决这个错误：

* 如果用来满足协议要求的所有操作都在同一个全局 actor（例如主 actor）上，那么可以将遵循本身隔离到该全局 actor。这样该遵循就可以在运行于该 actor 上的代码中使用，但不能被并发使用。可以像语言中的其他任何东西一样将遵循隔离到全局 actor，例如：
  ```swift
  @MainActor
  struct MyData: @MainActor P {
    func f() { }
  }
  ```

* 如果协议要求本身就是打算始终在正确的隔离域（例如主 actor）中使用的，只是协议本身没有描述这一要求，那么可以用 `@preconcurrency` 来标记这个遵循。这种做法会把隔离检查转移到运行时断言中：如果某个操作在没有处于正确 actor 上的情况下被调用，就会产生致命错误。`@preconcurrency` 遵循可以这样编写：
  ```swift
  @MainActor
  struct MyData: @preconcurrency P {
    func f() { }
  }
  ```

* 如果该遵循需要能在任何地方使用，那么用来满足其要求的每个操作都必须标记为 `nonisolated`。这意味着它们将无法访问任何特定于 actor 的操作或状态，因为这些操作可以从任何地方被并发调用。结果如下所示：
  ```swift
  @MainActor
  struct MyData: P {
    nonisolated func f() { }
  }
  ```

## 存储属性

当遵循一个具有只读属性的协议时，还有一个额外的选择：将属性定义为 `nonisolated let`。这会让它们成为不可变的，并且可以被并发访问。例如：

```swift
@MainActor
class MyModel: ObservableObject, Identifiable {
  var id = UUID()
   // |- note: main actor-isolated property 'id' cannot satisfy nonisolated requirement
   // `- note: change property 'id' to a 'nonisolated let' constant
  var count = 0
}
```

通过将 `id` 从 `var` 改为 `nonisolated let`，任何使用 `Identifiable` 的泛型代码都可以从任何隔离区域安全地读取 `id`：

```swift
@MainActor
class MyModel: ObservableObject, Identifiable {
  nonisolated let id = UUID()
  var count = 0
}
```

## See Also

- [隔离遵循](isolated-conformances.md)

# Sendable 元类型（SendableMetatypes）

## 概述

在并发代码中共享的类型通常需要遵循 `Sendable`。在泛型代码中共享泛型参数 `T` 类型的参数时也是如此。例如，在严格并发检查下，下面的代码会产生错误

```swift
func doSomethingElsewhere<T>(_ value: T) {
  Task { @concurrent in
    print(value) // warning: capture of non-Sendable type 'T'
  }
}
```

因为 `value` 可能具有一个不能安全共享的非 Sendable 类型。为了解决这一潜在的数据竞争，可以将类型 `T` 标记为 `Sendable`：

```swift
func doSomethingElsewhere<T: Sendable>(_ value: T) {
  Task { @concurrent in
    print(value)
  }
}
```

当传递的是类型 `T` 本身而不是 `T` 类型的值时，也会出现同样的问题。编译器会通过指出 `T` 的元类型（写作 `T.Type`）不是 `Sendable` 的来提示此类问题：

```swift
protocol P {
  static func doSomething()
}

func doSomethingStatic<T: P>(_: T.Type) {
  Task { @concurrent in
    T.doSomething() // warning: capture of non-Sendable type 'T.Type' in an isolated closure
  }
}
```

在这些情况下，应当要求该类型参数遵循 `SendableMetatype` 协议，例如：

```swift
func doSomethingStatic<T: P & SendableMetatype>(_: T.Type) {
  Task { @concurrent in
    T.doSomething()
  }
}
```

`SendableMetatype` 要求允许函数在并发代码中共享类型 `T`。为了保持数据竞争安全，它会阻止调用方在调用中使用隔离遵循。例如，下面的代码会因为数据竞争而被拒绝：

```swift
@MainActor
class C: @MainActor P {
  static func doSomething() { }
}

@MainActor
func test(c: C) {
  doSomethingStatic(C.self) // error: main actor-isolated conformance of 'C' to 'P' cannot satisfy conformance requirement for a 'Sendable' type parameter
}

```

`C` 对 `P` 的遵循只能在主 actor 上使用，因此不能将其提供给 `doSomethingStatic`，因为后者会在另一个并发任务中调用该遵循。

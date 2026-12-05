# 不安全的可变全局变量和静态变量（MutableGlobalVariable）


## 概述

可以从任何地方访问的可变全局变量和静态变量，可能会导致程序中出现数据竞争。要解决这个错误，请将状态改为不可变，或者用全局 actor 来保护它。

并发检查禁止 `nonisolated` 的可变全局变量和静态变量，因为它们可以同时从任意并发域中被访问，从而导致数据竞争。

例如：

```swift
struct Constants {
  static var value = 10
}
```

在完整并发检查下构建这段代码，编译器会指出这个不安全的静态变量：

```
| struct Constants {
|   static var value = 10
|              |- error: static property 'value' is not concurrency-safe because it is nonisolated global shared mutable state
|              |- note: convert 'value' to a 'let' constant to make 'Sendable' shared state immutable
|              |- note: add '@MainActor' to make static property 'value' part of global actor 'MainActor'
|              `- note: disable concurrency-safety checks if accesses are protected by an external synchronization mechanism
```

如果该变量的类型遵循 `Sendable`，并且它的值从不改变，那么常见的修复方法是把 `var` 改为 `let`，使状态不可变。不可变状态可以安全地被并发访问！

如果你谨慎地以不会导致数据竞争的方式访问这个全局变量，例如将所有访问都包裹在锁或调度队列等外部同步机制中，那么你可以使用 `nonisolated(unsafe)` 来选择退出并发检查：

```swift
  nonisolated(unsafe) static var value = 10
```

现在考虑一个类型不遵循 `Sendable` 的静态变量：

```swift
class MyModel {
  static let shared = MyModel()

  // mutable state
}
```

在完整并发检查下，这段代码同样会被诊断。尽管 `shared` 变量是一个 `let` 常量，但 `MyModel` 类型不是 `Sendable` 的，因此它可能拥有可变的存储属性。这种情况下常见的修复方法是将该变量隔离到主 actor：

```swift
class MyModel {
  @MainActor
  static let shared = MyModel()
}
```

或者，将 `MyModel` 类隔离到主 actor，这也会使该类型成为 `Sendable` 的，因为主 actor 会保护对所有可变状态的访问：

```swift
@MainActor
class MyModel {
  static let shared = MyModel()
}
```

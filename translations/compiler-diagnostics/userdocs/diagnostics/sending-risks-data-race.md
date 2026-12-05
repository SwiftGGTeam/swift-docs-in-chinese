# 发送值有引发数据竞争的风险（SendingRisksDataRace）

## 概述

在并发任务之间共享可变状态，可能会导致程序中出现数据竞争。要解决这个错误，请确保同一时间只在一个任务中访问可变状态。

如果一个类型不遵循 `Sendable`，编译器会强制要求该类型的每个实例在同一时间只被一个并发域访问。`sending 'x' risks causing data races` 错误表示你的代码可能会同时从多个并发域访问一个非 `Sendable` 的值。

例如，如果一个值可以从主 actor 访问，那么在主 actor 仍能访问它的情况下，将同一个实例发送到另一个并发域是无效的。在主 actor 上调用某个类的 `async` 函数时，这种错误很常见：

```swift
class Person {
  var name: String = ""

  func printNameConcurrently() async {
    print(name)
  }
}

@MainActor
func onMainActor(person: Person) async {
  await person.printNameConcurrently()
}
```

上面的代码会产生：

```
await person.printNameConcurrently()
            |- error: sending 'person' risks causing data races
            `- note: sending main actor-isolated 'person' to nonisolated instance method 'printNameConcurrently()' risks causing data races between nonisolated and main actor-isolated uses
```

出现这个错误，是因为 `printNameConcurrently` 函数在主 actor 之外运行，而 `onMainActor` 函数在等待 `printNameConcurrently` 完成时会挂起。在挂起期间，主 actor 可以运行其他仍能访问 `person` 的任务，这可能导致数据竞争。

最常见的修复方式，是使用 `nonisolated(nonsending)` 说明符，让该 `async` 方法在调用方的 actor 上运行：

```swift
class Person {
  var name: String = ""

  nonisolated(nonsending)
  func printNameConcurrently() async {
    print(name)
  }
}

@MainActor
func onMainActor(person: Person) async {
  await person.printNameConcurrently()
}
```

这消除了数据竞争的风险，因为 `printNameConcurrently` 会继续在主 actor 上运行，所以对 `person` 的所有访问都是串行化的。

你也可以启用即将推出的特性 `NonisolatedNonsendingByDefault`，让 `nonisolated(nonsending)` 成为非 `Sendable` 类型上异步函数的默认行为。

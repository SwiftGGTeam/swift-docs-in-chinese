# 非 Sendable 类型与 Objective-C 互操作（NonSendableObjCInterop）

## 概述

`async` 的 actor 隔离方法可以通过 `@objc` 暴露给 Objective-C。这些方法会以带有完成处理程序参数的形式被导入到 Objective-C 中。当 Objective-C 代码调用其中任何一个方法时，都会创建一个非结构化任务，该任务在 actor 的隔离中调用 `async` Swift 方法，并最终将结果转发给完成处理程序。

由于 Objective-C 并不了解 actor 隔离，方法签名中涉及的任何类型（无论是作为参数还是结果）都会跨越 actor 边界，因此都必须是 `Sendable` 的。否则，在完整并发检查下，这种跨越会被诊断出来。在 Swift 6 语言模式下，这是一个错误。

例如：

```swift
@objc
class Succulent: NSObject {
    var waterLevel = 0
}

actor Nursery: NSObject {
    var storedSucculent = Succulent()

    @objc
    func getSucculent() async -> Succulent { // error: non-Sendable type 'Succulent' returned by actor-isolated '@objc' instance method 'getSucculent()' cannot cross actor boundary
        return storedSucculent
    }

    @objc
    func setSucculent(to succulent: Succulent) async { // error: non-Sendable parameter type 'Succulent' of actor-isolated '@objc' instance method 'setSucculent(to:)' cannot cross actor boundary
        storedSucculent = succulent
    }
}
```

在这里，`getSucculent() async` 将一个非 Sendable 的 `Succulent` 类型返回给 Objective-C，但接收 `Succulent` 的 Objective-C 代码并不在该 actor 实例的隔离中，这意味着跨越了隔离边界。类似地，`setSucculent(to succulent: Succulent) async` 将一个 `Succulent` 从 Objective-C 代码（它不可能被隔离到 `Nursery` actor 实例）传入该实例的隔离中，这同样意味着跨越了隔离边界。这对非 Sendable 类型来说是不安全的。

有几种可行的方法可以解决这个问题。

## 让所有参数和结果都是 `Sendable` 的

如果方法的所有参数和结果类型都是 `Sendable` 的，那么将它们发送到任何隔离边界之外都是安全的。

```swift
@objc
final class Succulent: NSObject, Sendable {
    let waterLevel = 0
}

actor Nursery: NSObject {
    var storedSucculent = Succulent()

    @objc func getSucculent() async -> Succulent { // OK
        return storedSucculent
    }

    @objc func setSucculent(to succulent: Succulent) async { // OK
        storedSucculent = succulent
    }
}
```

可以通过显式的 `Sendable` 遵循或 `@MainActor` 标注让类型成为 `Sendable` 的；如果类型已经通过锁或队列等其他同步机制实现了线程安全，也可以使用 `@unchecked Sendable`。

## 使用 `@MainActor` 这样的全局 actor

另一种解决方案是使用全局 actor（例如 `@MainActor`）而非 actor 实例，来保护需要从 Objective-C 访问的可变状态：

```swift
@objc
class Succulent: NSObject {
    var waterLevel = 0
}

@MainActor
final class Nursery: NSObject {
    var storedSucculent = Succulent()

    @objc func getSucculent() async -> Succulent { // OK
        return storedSucculent
    }

    @objc func setSucculent(to succulent: Succulent) async { // OK
        storedSucculent = succulent
    }
}
```

不过，在 Objective-C 一侧，必须注意只在该全局 actor 的执行器上调用这些方法。对于主 actor 来说，这意味着只在主线程上调用这些方法。

## 将非 Sendable 的参数或结果标记为 `sending`

如果参数或结果无法成为 `Sendable` 的，而实现又需要被隔离到某个 actor 实例（Objective-C 对此并不知情），那么在足够小心的前提下，仍然可以将这些参数或结果标记为 `sending`。对于 Swift 代码，编译器会确保使用 `sending` 将非 Sendable 值跨入不同的隔离是安全的，方法是让这些值在被发送之后，在其原来的隔离中不再可用。然而，对于 Objective-C，这一点无法被检查，因此需要格外小心，确保传给 `sending` 参数的值在被发送之后永远不再被使用。如果不复制该值并发送副本，这一点可能很难保证。在 Objective-C 中将某个值传给 `sending` 参数之后再使用它，可能会导致数据竞争。

## See Also

- [无法在父类非 Sendable 的情况下遵循 Sendable（NonSendableSuperclass）](non-sendable-superclass.md)
- [从 actor 中取出非 Sendable 值（NonSendableExitingActor）](getting-non-sendable-values-out-of-actors.md)
- [`TaskLocal`](https://developer.apple.com/documentation/swift/tasklocal)

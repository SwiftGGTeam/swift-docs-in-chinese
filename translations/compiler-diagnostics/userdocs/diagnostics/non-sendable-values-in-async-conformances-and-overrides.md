# 异步遵循和重写中的非 Sendable 值（NonSendableInAsyncConformanceOrOverride）

## 概述

满足某个协议要求（或重写某个父类方法）的 `async` 方法，可以被隔离到与它所满足的要求不同的 actor 上。之所以允许这样做，是因为调用 `async` 方法会挂起调用者，让实现在其指定的隔离中恢复执行。（这同样适用于 `get async` 访问器。）

当两种隔离不同时，方法的参数和结果就必须在它们之间跨越。只有对 `Sendable` 值来说这种跨越才是安全的，因此编译器会拒绝非 Sendable 值的跨越。

例如：

```swift
class Plant {
    var height = 0
}

protocol PlantJournal {
    func record(plant: Plant) async
}

@MainActor
class GardenJournal: PlantJournal {
    func record(plant: Plant) async { // error: non-Sendable parameter type 'Plant' cannot be sent from caller of protocol requirement 'record(plant:)' into main actor-isolated implementation
        print("Recorded plant at \(plant.height) cm tall")
    }
}
```

在这里，`GardenJournal` 的实现被隔离到主 actor，而 `PlantJournal` 的要求则没有。处于不同隔离中的调用者在调用 `record(plant:)` 时，会将一个非 Sendable 的 `Plant` 传入隔离到主 actor 的实现中。由于这个值无法安全地跨越，在完整并发检查下编译器会对该实现进行诊断。在 Swift 6 语言模式下，这是一个错误。

有几种可行的方法可以解决这个问题。

## 使用隔离遵循

如果你只需要在某个特定的全局 actor 隔离中使用该遵循，那么可以编写一个隔离遵循。这意味着协议方法只能从该隔离中调用，因此非 Sendable 值就无需在不同隔离之间跨越。当类型已经具有全局 actor 隔离时，这种做法可能尤为自然。

```swift
class Plant {
    var height = 0
}

protocol PlantJournal {
    func record(plant: Plant) async
}

@MainActor
class GardenJournal: @MainActor PlantJournal {
    func record(plant: Plant) async { // OK, any caller of `record` is already on MainActor.
        print("Recorded plant at \(plant.height) cm tall")
    }
}
```

即将推出的特性 `InferIsolatedConformances` 会为隔离到全局 actor 的类型自动推断出像上面这样的隔离遵循，而无需在遵循本身上写出 `@MainActor`。

## 让所有参数和结果都是 `Sendable` 的

如果函数的所有参数和结果类型都是 `Sendable` 的，那么在任何隔离之间发送它们都是安全的。通常，使用 `struct` 或 `enum` 这样的值类型是最简单的选择，因为它们隐式地是 `Sendable` 的。这样，实现具有不同的隔离就不再是问题了：

```swift
struct Plant {
    var height = 0
}

protocol PlantJournal {
    func record(plant: Plant) async
}

@MainActor
class GardenJournal: PlantJournal {
    func record(plant: Plant) async { // OK, sending `Plant` from another isolation is safe.
        print("Recorded plant at \(plant.height) cm tall")
    }
}
```

可以通过显式的 `Sendable` 遵循或 `@MainActor` 这样的全局 actor 标注让引用类型成为 `Sendable` 的；如果类型已经通过锁或队列等其他同步机制实现了线程安全，也可以使用 `@unchecked Sendable`。

## 让协议和实现的隔离保持一致

当然，让所有参数和结果都成为 `Sendable` 并不总是可行的。由于问题出在协议或父类方法与其实现具有不同的隔离上，另一种解决方案是对协议或实现进行标注，让它们使用相同的隔离：

```swift
class Plant {
    var height = 0
}

@MainActor
protocol PlantJournal {
    func record(plant: Plant) async
}

@MainActor
class GardenJournal: PlantJournal {
    func record(plant: Plant) async { // OK
        print("Recorded plant at \(plant.height) cm tall")
    }
}
```

这意味着这些方法的所有调用者也都需要处于相同的隔离中。对于上面的例子，对 `journal.record(plant: plant)` 的调用需要在隔离到主 actor 的上下文中进行。

## 将非 Sendable 的参数或结果标记为 `sending`

如果参数或结果无法成为 `Sendable` 的，而实现又需要与协议或父类不同的隔离，那么仍然可以将这些参数或结果标记为 `sending`。编译器会确保使用 `sending` 将非 Sendable 值跨入不同的隔离是安全的，方法是让这些值在被发送之后，在其原来的隔离中不再可用。不过，由于 `sending` 必须声明在要求上，它就成了协议对每个遵循的约定的一部分，即使是那些隔离本来就一致、原本并不需要它的遵循也不例外。

```swift
class Plant {
    var height = 0
}

protocol PlantJournal {
    func record(plant: sending Plant) async
}

@MainActor
class GardenJournal: PlantJournal {
    func record(plant: sending Plant) async { // OK
        print("Recorded plant at \(plant.height) cm tall")
    }
}
```

## See Also

- [跨入 actor 隔离代码的协议遵循（ConformanceIsolation）](conformance-isolation.md)
- [发送值有导致数据竞争的风险（SendingRisksDataRace）](sending-risks-data-race.md)
- [隔离遵循（IsolatedConformances）](isolated-conformances.md)

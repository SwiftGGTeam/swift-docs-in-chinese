# 从 actor 中取出非 Sendable 值（NonSendableExitingActor）

## 概述

当使用 actor 来保护一个非 Sendable 值时，编译器会强制要求该非 Sendable 值始终留在 actor 实例的隔离中。启用完整并发检查后，从不同的隔离中访问 actor 的非 Sendable 类型属性会被诊断出来。在 Swift 6 语言模式下，这是一个错误。

例如：

```swift
class Plant {
    var height = 0
}

actor Terrarium {
    var label = "Yarrow"
    let plant = Plant()
}

nonisolated func growAndReport(in terrarium: Terrarium, by amount: Int) async {
    let label = await terrarium.label // Fine, `label` is Sendable.
    let plant = await terrarium.plant // error: non-Sendable type 'Plant' of property 'plant' cannot exit actor-isolated context
    plant.height += amount
    print("\(label) is now \(plant.height) cm tall")
}
```

actor 隔离的属性中的非 Sendable 类型无法安全地被并发访问，即使是用 `let` 声明的也不行。这是因为 `let` 声明可以持有一个带有内部可变状态的类型，比如上例中 `Plant` 的 `height`。如果让 `Plant` 引用离开 `Terrarium` 实例的隔离，就会允许并发修改，这就是数据竞争。

使用 actor 时，一种有用的模式是只使用 `Sendable` 类型来将信息传入和传出 actor。你可以通过直接在 actor 中编写函数来做到这一点：

```swift
class Plant {
    var height = 0
}

actor Terrarium {
    var label = "Yarrow"
    let plant = Plant()

    func growAndReport(by amount: Int) { // amount is an Int, which is Sendable
        plant.height += amount // OK
        print("\(label) is now \(plant.height) cm tall")
    }
}
```

或者，如果使用的是 `@MainActor` 这样的全局 actor，可以将访问非 Sendable 值的函数隔离到该全局 actor，这样这些值就永远不必离开它们的隔离：

```swift
class Plant {
    var height = 0
}

@MainActor
final class Terrarium {
    var label = "Yarrow"
    let plant = Plant()
}

@MainActor
func growAndReport(in terrarium: Terrarium, by amount: Int) {
    let plant = terrarium.plant // OK
    plant.height += amount
    print("\(terrarium.label) is now \(plant.height) cm tall")
}
```

通过将整个函数移入 actor 隔离的代码中，你或许还能减少挂起点的数量，甚至让函数变成同步的。这可以让代码更简单，因为当你在某个 actor 上同步运行代码时，编译器保证不会有其他代码修改受该 actor 保护的状态。

一旦你愿意重新考虑 `Terrarium` 属于哪种隔离（如上面的 `@MainActor` 示例），也值得考虑一下 `Terrarium` 到底是否需要隔离。在某些情况下，你的类型可能本来就是在不被发送的情况下使用的，因而既不需要是 `Sendable` 的，也不需要被隔离。编译器仍然会确保 `Terrarium` 的调用者保护好它，也就是把问题推到上一层：

```swift
class Plant {
    var height = 0
}

class Terrarium {
    var label = "Yarrow"
    let plant = Plant()
}

nonisolated func growAndReport(in terrarium: Terrarium, by amount: Int) {
    let label = terrarium.label
    let plant = terrarium.plant
    plant.height += amount
    print("\(label) is now \(plant.height) cm tall")
}
```

## See Also

- [发送值有导致数据竞争的风险（SendingRisksDataRace）](sending-risks-data-race.md)
- [跨隔离数据竞争（RegionIsolationCrossIsolationDataRace）](region-isolation-cross-isolation-data-race.md)

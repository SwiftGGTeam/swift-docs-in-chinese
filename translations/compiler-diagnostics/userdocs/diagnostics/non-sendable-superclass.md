# 无法在父类非 Sendable 的情况下遵循 Sendable（NonSendableSuperclass）

## 概述

当一个类继承自一个非 Sendable 的父类时，它不能遵循 `Sendable`。之所以有这条禁令，是因为父类可以自由地修改其公开的 API 或内部实现，而这些修改可能会让 `Sendable` 遵循变得不安全。考虑下面这样的代码：

```swift
class MIDIDevice {}

// ...

final class MIDISynth: MIDIDevice, Sendable {}
//          |          `- note: inherits from non-Sendable class 'MIDIDevice'
//          |- error: class 'MIDISynth' cannot conform to the 'Sendable' protocol
//          `- note: a 'Sendable' class cannot inherit from a non-Sendable class
```

由于 `MIDIDevice` 不是 `Sendable` 的，它可以公开可变状态：

```swift
class MIDIDevice {
  var activeNotes: [Note] = []
}
```

`MIDISynth` 会继承 `activeNotes`，而如果将 `MIDISynth` 视为 `Sendable`，就会允许 `activeNotes` 被并发修改，从而带来数据竞争的风险。

通常，像 `@MainActor` 这样的全局 actor 意味着 `Sendable`，但出于同样的原因，对于父类非 Sendable 的类，情况并非如此。

```swift
@MainActor class MIDISynth: MIDIDevice {} // Not implicitly Sendable!
```

如果 `@MainActor` 让 `MIDISynth` 遵循了 `Sendable`，那么 `MIDISynth` 就可以被发送到多个 actor，向上转型为 `MIDIDevice`，然后被并发修改：

```swift
@MainActor
func useSynth(_ synth: MIDISynth) {
  Task.detached { // sending would only be possible if MIDISynth were Sendable
    let device: MIDIDevice = synth  // upcast strips the @MainActor isolation
    device.activeNotes.append(.A)   // mutates off the main actor...
  }
  synth.activeNotes.append(.C)      // ...racing with the detached task's mutation
}
```

然而，由于 `MIDISynth` *不*允许遵循 `Sendable`，在主 actor 上仍然引用它的同时将它发送给某个任务就会报错。

## 如何修复

如果你需要发送一个继承自非 Sendable 父类的类，有以下几种选择：

- 如果父类是你编写的，就将父类隔离到某个全局 actor。这样它的状态就受到 actor 保护，基类会隐式地成为 `Sendable`，子类也会继承这个遵循：

  ```swift
  @MainActor
  class MIDIDevice {
    var activeNotes: [Note] = []
  }

  class MIDISynth: MIDIDevice {} // inherits Sendable and @MainActor from MIDIDevice
  ```

- 如果你无法控制父类，并且你能自行保证继承来的状态和子类状态的安全性，那么可以使用 `@unchecked Sendable` 来遵循：

  ```swift
  class MIDISynth: MIDIDevice, @unchecked Sendable {}
  ```

- 这一选择同样适用于隔离到全局 actor 的子类，但要注意，你的子类在被发送之后可能会被向上转型，因此 actor 隔离并不足以保护继承来的状态：

  ```swift
  @MainActor
  class MIDISynth: MIDIDevice, @unchecked Sendable {}
  ```

- 不去尝试遵循 `Sendable`，而是将你需要共享的类实例存储在一个同步容器中，例如 `Mutex`：

  ```swift
  import Synchronization

  let synth = Mutex(MIDISynth())

  Task.detached {
    synth.withLock { $0.activeNotes.append(.A) }
  }
  ```

## `NSObject`

直接继承自 `NSObject` 是一个例外。`NSObject` 没有、将来也不会公开可变的存储属性，因此为了与 Objective-C 互操作，其直接子类可以遵循 `Sendable`。

## See Also

- [不可用的 Sendable 遵循（UnavailableSendableConformance）](unavailable-sendable-conformance.md)
- [SE-0434：全局 actor 隔离类型的可用性](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0434-global-actor-isolated-types-usability.md)
- [Sendable 类型](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/concurrency/#可发送类型)
- [公开类型声明上的显式 `Sendable` 标注（ExplicitSendable）](explicit-sendable-annotations.md)

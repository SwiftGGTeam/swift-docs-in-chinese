# 不可用的 Sendable 遵循（UnavailableSendableConformance）

## 概述

不可用的 Sendable 遵循是对遵循 `Sendable` 的显式禁止。声明方式是使用 `available` 特性将该遵循标记为 `unavailable`。与其他遵循一样，不可用的遵循也会被子类继承。为 `Sendable` 协议提供一个不可用的遵循，就表明该类型及其子类都不得遵循 `Sendable`：

```swift
class ImageLoader {}

@available(*, unavailable)
extension ImageLoader: Sendable {}
```

假设你继承了一个带有不可用 `Sendable` 遵循的类型：

```swift
final class ThumbnailLoader: ImageLoader, @unchecked Sendable {}
```

这会产生类似这样的警告：

```
| final class ThumbnailLoader: ImageLoader, @unchecked Sendable {}
|             |                                        `- warning: 'ThumbnailLoader' inherits an unavailable 'Sendable' conformance; conforming here risks data races
|             `- note: 'ThumbnailLoader' inherits unavailable conformance to protocol 'Sendable' from superclass here
```

不可用的 `Sendable` 遵循意味着该类型不满足 `Sendable` 的条件，因此将它或它的任何子类视为 `Sendable` 都是不安全的。假设 `ImageLoader` 来自某个库，它带有可变的实现细节（例如一个未同步的缓存），这使得发送它是不安全的，因此库作者使用了不可用的遵循，以确保它永远不会被视为 `Sendable`。在并发域之间共享一个 `ImageLoader` 会造成数据竞争。你的 `ThumbnailLoader` 子类继承了这些实现细节，所以它也不得被标记为 `Sendable`。

这些规则同样适用于类型的扩展；如果一个类型在定义时带有不可用的 `Sendable` 遵循，你就不应该通过扩展让它遵循 `Sendable`。将非 `Sendable` 类型视为 `Sendable`，会导致无法强制保证竞争安全。

## 抑制遵循

通过编写 `~Sendable`，一个类型可以抑制推断出的 `Sendable` 遵循，同时又不妨碍子类为状态添加保护并遵循 `Sendable`。父类也可以使用 `~Sendable`，让子类自行选择是否成为 `Sendable`。

```swift
class ImageLoader: ~Sendable {
  // Not thread safe.
}

final class ThreadSafeImageLoader: ImageLoader, @unchecked Sendable {
  // Protects state from ImageLoader in some way that makes it safe to access i.e. via a lock.
}
```

## Sendable 包装器

要解决这个警告，不要试图让非 `Sendable` 类型遵循 `Sendable`，而是创建一个确保独占访问的 `Sendable` 包装器，或者将该类型包装在本身就是 `Sendable` 的 `Mutex` 中。

```swift
actor SendableImageLoader {
  let loader: ImageLoader
  // ...
}
```

## See Also

- [Sendable 类型][sendable-types]
- [隐式遵循协议][implicit-conformance]
- [SE-0518：用 ~Sendable 显式标记非 Sendable 类型][SE-0518]
- [SE-0337：向并发检查的渐进式迁移][SE-0337]
- [SE-0364：针对外部类型追溯遵循的警告][SE-0364]

[sendable-types]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/concurrency/#可发送类型
[implicit-conformance]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/protocols/#对协议的隐式遵循
[SE-0518]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0518-tilde-sendable.md
[SE-0337]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0337-support-incremental-migration-to-concurrency-checking.md#sendable-conformance-status
[SE-0364]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0364-retroactive-conformance-warning.md

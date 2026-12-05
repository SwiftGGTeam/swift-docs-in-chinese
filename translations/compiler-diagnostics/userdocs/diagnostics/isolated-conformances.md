# 隔离遵循（IsolatedConformances）

## 概述

在 actor 之外使用隔离遵循可能会导致程序中出现数据竞争。要解决这些错误，请只在 actor 内部使用隔离遵循。

协议遵循可以被隔离到某个特定的全局 actor，这意味着该遵循只能被运行在该 actor 上的代码使用。隔离遵循通过在遵循本身上指定全局 actor 来表示：

```swift
protocol P {
  func f()
}

@MainActor
class MyType: @MainActor P {
  /*@MainActor*/ func f() {
    // must be called on the main actor
  }
}
```

如果在不能保证于同一全局 actor 上执行的代码中直接访问该遵循，Swift 就会产生诊断。例如：

```swift
func acceptP<T: P>(_ value: T) { }

/*nonisolated*/ func useIsolatedConformance(myType: MyType) {
  acceptP(myType) // error: main actor-isolated conformance of 'MyType' to 'P' cannot be used in nonisolated context
}
```

要解决这个问题，请将这段代码标记为与它试图使用的遵循具有相同的全局 actor。在这个例子中，将 `useIsolatedConformance` 标记为 `@MainActor`，这样就能保证这段代码在主 actor 上执行。

隔离遵循不能与 `Sendable` 要求一起使用，因为这样做会让该遵循跨越隔离边界，并在全局 actor 之外被使用。例如：

```swift
func acceptSendableP<T: P & Sendable>(_ value: T) { }

@MainActor func useIsolatedConformanceOnMainActor(myType: MyType) {
  acceptSendableP(myType) // error: main-actor-isolated conformance of 'MyType' to 'P' cannot satisfy conformance requirement for 'Sendable' type parameter 'T'
}
```

要解决这些错误，可以将遵循本身标记为 `nonisolated`，或者让泛型函数不再要求 `Sendable`。

# 无类型的 throws（UntypedThrows）

Swift 函数可以使用 `throws` 声明它可能抛出错误，并且可以选择性地提供一个具体的抛出错误类型：

## 概述

```swift
func canThrowAnything() throws { ... }          // untyped throws
func canThrowMyError() throws(MyError) { ... }  // typed throws (only throws MyError)
```

当省略具体的抛出错误类型时，将改用 `any Error`。抛出 `any Error` 类型的错误会涉及一次堆分配以及引用计数开销。因此，对性能高度敏感的代码应当优先使用有类型的 throws，而不是无类型的 throws。

## See Also

- [SE-0413：有类型的 throws](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0413-typed-throws.md)

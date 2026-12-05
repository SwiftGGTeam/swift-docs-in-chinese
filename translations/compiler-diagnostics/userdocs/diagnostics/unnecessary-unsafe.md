# 不必要的 unsafe（UnnecessaryUnsafe）

## 概述

当 `unsafe` 标记出现在一个不包含任何不安全操作的表达式上时，就会发出这个警告。该标记可能是预先添加的，也可能它原本所需要的不安全操作已不再被视为不安全。

该组是 <doc:unnecessary-effect-marker> 的子组。

## 示例

一些名称中带有“unsafe”的 API 实际上被标注为 `@safe`。例如，在指定了 `-strict-memory-safety` 时，调用 `Array.withUnsafeBytes(_:)` 并不需要 `unsafe` 标记：

```swift
func process(_ values: [UInt8]) {
  // warning: no unsafe operations occur within 'unsafe' expression
  unsafe values.withUnsafeBytes { _ in
    print("Processing \(values.count) bytes")
  }
}
```

对 `withUnsafeBytes(_:)` 的调用本身是安全的，而且闭包体中没有执行任何不安全操作，因此外层的 `unsafe` 是不必要的。真正的不安全操作是在闭包内部使用缓冲区的指针，这可以在更靠近不安全来源的地方进行确认。

## 如何修复

从外层表达式中移除 `unsafe` 标记。如果闭包内部的某个用法才是真正不安全的操作，那么只标记该用法：

```swift
func process(_ values: [UInt8]) {
  values.withUnsafeBytes { buffer in
    let first = unsafe buffer.first ?? 0
    print("First byte: \(first)")
  }
}
```

## See Also

- <doc:unnecessary-effect-marker>
- <doc:strict-memory-safety>

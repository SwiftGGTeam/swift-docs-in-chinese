# 为元组成员添加标签并为闭包参数命名

当元组成员和闭包参数出现在你的 API 中时，为元组成员添加标签，并为闭包参数命名。

## 概述

这些名称具有解释作用，可以在文档注释中引用，还能以富有表达力的方式访问元组成员。

```swift
/// Ensure that we hold uniquely-referenced storage for at least
/// `requestedCapacity` elements.
///
/// If more storage is needed, `allocate` is called with
/// **`byteCount`** equal to the number of maximally-aligned
/// bytes to allocate.
///
/// - Returns:
///   - **reallocated**: `true` if a new block of memory
///     was allocated; otherwise, `false`.
///   - **capacityChanged**: `true` if `capacity` was updated;
///     otherwise, `false`.
mutating func ensureUniqueStorage(
  minimumCapacity requestedCapacity: Int,
  allocate: (_ **byteCount**: Int) -> UnsafePointer<Void>
) -> (**reallocated:** Bool, **capacityChanged:** Bool)
```

闭包参数的名称应该像顶层函数的参数名称那样选择（参阅 <doc:parameter-names-for-documentation>）。不支持在调用处出现的闭包实参标签。

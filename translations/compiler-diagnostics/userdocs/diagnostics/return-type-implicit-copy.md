# 返回时的隐式复制（ReturnTypeImplicitCopy）

## 概述

从函数和闭包中返回 `Array` 或 `Dictionary` 值是 Swift 中的常见模式。然而，这些集合类型由堆分配的存储作为支撑，从函数中返回它们会产生集合值的一次隐式复制。

## 问题

当函数返回 `Array` 或 `Dictionary` 时，它必须先在堆分配的底层存储中构造该集合。随后调用方会收到该集合值的一份副本——一个包含指向该存储的指针的包装结构体。尽管在返回边界处不会发生逐元素的深复制（Swift 的集合使用写时复制，将深复制推迟到修改时才进行），但堆分配本身是无法避免的，而且包装值的复制也有其自身的开销。

1. ***堆分配***：被调用的函数必须为其构造的集合在堆上分配底层存储。每次调用都要付出这一分配开销，并且在*调用方*使用完结果后，该存储会被释放。

2. ***引用计数***：底层存储是引用计数的。将包装值传递给调用方会涉及 retain/release 操作，而当调用方的副本离开作用域时，该存储必须被 release，并可能被释放。

在性能关键的*循环*中，这些开销尤其显著：每次迭代都调用一个返回集合的函数，会导致反复的内存分配和引用计数开销，而这些开销可能占据执行时间的大头。编译器通常无法消除这些开销，因为返回的集合可能会被修改或以某种方式逃逸，使优化器无法证明这次复制是不必要的。

```swift
// Each call allocates and returns a new array
func getVisibleItems() -> [Item] {
  // ... computes and returns a collection of items
}

// In a performance-critical loop, the costs of this operation are incurred on
// every iteration.
for frame in frames {
  let items = getVisibleItems() // allocation + copy on each iteration
  render(items)
}
```

## 替代方案

### 1. 使用 `inout` 参数

将集合作为 `inout` 参数传入，而不是将其返回。这样函数就可以直接填充调用方的集合，无需分配并返回一个新值。

```swift
func getVisibleItems(_ result: inout [Item]) {
  // ... appends into the caller's collection
}

var items: [Item] = []
getVisibleItems(&items)
```

在循环中使用时，调用方可以通过清空并重新填充同一个集合，在各次迭代之间复用它，从而完全避免反复的堆分配。

```swift
var items: [Item] = []
for frame in frames {
  items.removeAll(keepingCapacity: true)
  getVisibleItems(&items)
  render(items)
}
```

### 2. 使用 `Span` 进行只读访问

当调用方只需要读取集合的元素而不需要取得其所有权时，可以考虑将数据以 [`Span`](https://developer.apple.com/documentation/swift/span) 的形式暴露出来。`Span` 是一个指向连续内存的不可逃逸视图。编译器保证 `Span` 的生命周期不会超过它所查看的数据，因此使用它不会带来额外的堆分配和引用计数开销。`Span` 值本身是一个只包含指针和计数的轻量级数据结构，创建和传递的开销都很低。

当函数要返回的数据已经存储在某个生命周期已知的地方时，这种方法效果很好。与其返回集合的副本，不如暴露一个 `Span`，提供对现有存储的视图：

```swift
struct Scene {
  var visibleItems: [Item]
  var visibleItemSpan: Span<Item> {
    self.visibleItems.span
  }
}

for frame in frames {
  let items = scene.visibleItemSpan // no allocation, no copy
  render(items)
}
```

### 3. 调整结构以避免返回临时集合

在某些情况下，函数构建一个集合，只是为了让调用方立即处理并丢弃它。这个集合本身是临时的，因此调用方并不需要拥有它的一份独立副本。可以调整这种模式的结构，让函数把数据传给调用方提供的闭包，而不是将其返回，从而完全避免内存分配。

例如，考虑栈类型上的 `pop` 操作，它自然会返回一个数组：

```swift
// Allocates a new array on every call
mutating func pop(count: Int) -> [Element] {
  let result = Array(items.suffix(count))
  items.removeLast(count)
  return result
}
```

作为替代，该函数可以通过闭包授予调用方对这些元素的临时只读访问权限，然后再移除它们。这样不会分配任何中间集合：

```swift
// Passes a view of the popped elements to the closure, then removes them
mutating func pop<T>(
  count: Int,
  _ body: (borrowing Span<Element>) -> T
) -> T {
  defer { items.removeLast(count) }
  return body(items.span.extracting(last: count))
}
```

调用方通过闭包处理这些元素，而从不拥有一个独立的集合：

```swift
stack.pop(count: n) { elements in
  for i in elements.indices {
    process(elements[i])
  }
}
```

## 总结

从函数中返回 `Array` 或 `Dictionary` 值会涉及堆分配和引用计数开销，这些开销在性能关键的代码路径中可能不断累积。可以使用 `inout` 参数让调用方提供并复用存储，使用 `Span` 进行不获取所有权的只读访问，或者调整代码结构以避免生成中间集合。这些替代方案可以消除返回集合值时产生的隐式复制。

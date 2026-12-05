# 格外注意不受约束的多态

格外注意不受约束的多态，以避免重载集合中出现歧义。

## 概述

不受约束的多态包括 `Any`、`AnyObject` 以及不受约束的泛型参数等类型。

⛔ 例如，考虑这个重载集合：

```swift
struct Array<Element> {
  /// Inserts `newElement` at `self.endIndex`.
  public mutating func append(_ newElement: Element)

  /// Inserts the contents of `newElements`, in order, at
  /// `self.endIndex`.
  public mutating func append<S: SequenceType>(_ newElements: S)
    where S.Generator.Element == Element
}
```

这些方法构成一个语义族，而且参数类型乍看起来截然不同。但是，当 `Element` 是 `Any` 时，单个元素可能与元素序列具有相同的类型。

⛔ 由于 `Element` 可以是 `Any`，这个调用在两个重载之间存在歧义：

```swift
var values: [Any] = [1, "a"]
values.append([2, 3, 4]) // [1, "a", [2, 3, 4]] or [1, "a", 2, 3, 4]?
```

✅ 为了消除歧义，应该更明确地命名第二个重载。

```swift
struct Array {
  /// Inserts `newElement` at `self.endIndex`.
  public mutating func append(_ newElement: Element)

  /// Inserts the contents of `newElements`, in order, at
  /// `self.endIndex`.
  public mutating func append<S: SequenceType>(**contentsOf** newElements: S)
    where S.Generator.Element == Element
}
```

注意新名称如何与文档注释更加匹配。在这个例子中，正是编写文档注释的过程，让 API 作者注意到了这个问题。

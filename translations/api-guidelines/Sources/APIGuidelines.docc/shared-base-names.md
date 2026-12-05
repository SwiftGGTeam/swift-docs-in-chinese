# 方法可以共享基本名称

当方法具有相同的基本含义，或者作用于不同的领域时，它们可以共享一个基本名称。

## 概述

<!-- Be conscious of grammatical ambiguity. Many words can act as
     either a noun or a verb, e.g. "insert," "record," "contract," and
     "drink." Consider how these dual roles may affect the clarity of
     your API. -->

✅ 例如，下面的做法是值得鼓励的，因为这些方法做的本质上是同样的事情：

```swift
extension Shape {
  /// Returns `true` if `other` is within the area of `self`;
  /// otherwise, `false`.
  func **contains**(_ other: **Point**) -> Bool { ... }

  /// Returns `true` if `other` is entirely within the area of `self`;
  /// otherwise, `false`.
  func **contains**(_ other: **Shape**) -> Bool { ... }

  /// Returns `true` if `other` is within the area of `self`;
  /// otherwise, `false`.
  func **contains**(_ other: **LineSegment**) -> Bool { ... }
}
```

✅ 而且由于几何类型和集合属于不同的领域，在同一个程序中这样做也没有问题：

```swift
extension Collection where Element : Equatable {
  /// Returns `true` if `self` contains an element equal to
  /// `sought`; otherwise, `false`.
  func **contains**(_ sought: Element) -> Bool { ... }
}
```

⛔ 但是，这些 `index` 方法的语义不同，本应采用不同的命名：

```swift
extension Database {
  /// Rebuilds the database's search index
  func **index**() { ... }

  /// Returns the `n`th row in the given table.
  func **index**(_ n: Int, inTable: TableID) -> TableRow { ... }
}
```

⛔ 最后，避免“基于返回类型的重载”，因为在存在类型推断的情况下它会导致歧义。

```swift
extension Box {
  /// Returns the `Int` stored in `self`, if any, and
  /// `nil` otherwise.
  func **value**() -> Int? { ... }

  /// Returns the `String` stored in `self`, if any, and
  /// `nil` otherwise.
  func **value**() -> String? { ... }
}
```

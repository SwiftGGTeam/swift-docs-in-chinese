# 利用带默认值的参数

当能简化常见用法时，利用带默认值的参数。

## 概述

任何只有一个常用值的参数都适合设置默认值。默认实参通过隐藏无关信息来提高可读性。

⛔ 显式传入每个选项，会把唯一重要的实参埋没在调用者很少修改的值当中：

```swift
let order = lastName.compare(
  royalFamilyName**, options: [], range: nil, locale: nil**)
```

✅ 可以变得简单得多：

```swift
let order = lastName.**compare(royalFamilyName)**
```

默认实参通常比使用方法族更可取，因为它们给试图理解 API 的人带来的认知负担更小。

✅ 一个带默认值的方法就可以取代下面的整个方法族，而认知成本要低得多：

```swift
extension String {
  /// *...description...*
  public func compare(
     _ other: String, options: CompareOptions **= []**,
     range: Range<Index>? **= nil**, locale: Locale? **= nil**
  ) -> Ordering
}
```

⛔ 上面的方法也许并不简单，但比下面这种要简单得多：

```swift
extension String {
  /// *...description 1...*
  public func **compare**(_ other: String) -> Ordering
  /// *...description 2...*
  public func **compare**(_ other: String, options: CompareOptions) -> Ordering
  /// *...description 3...*
  public func **compare**(
     _ other: String, options: CompareOptions, range: Range<Index>) -> Ordering
  /// *...description 4...*
  public func **compare**(
     _ other: String, options: StringCompareOptions,
     range: Range<Index>, locale: Locale) -> Ordering
}
```

方法族中的每个成员都需要单独编写文档，用户也需要逐一理解。要在它们之间做出选择，用户需要理解所有成员，而且偶尔出现的令人意外的关系（例如，`foo(bar: nil)` 和 `foo()` 并不总是等价的）会让这变成一个繁琐的过程：在几乎相同的文档中找出细微的差别。使用一个带默认值的方法，能提供好得多的编程体验。

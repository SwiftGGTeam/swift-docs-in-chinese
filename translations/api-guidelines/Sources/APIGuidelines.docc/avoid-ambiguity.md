# 包含避免歧义所需的词

包含所有必要的词，以免阅读使用该名称的代码的人产生歧义。

## 概述

✅ 例如，考虑一个移除集合中给定位置元素的方法。

```swift
extension List {
  public mutating func remove(at position: Index) -> Element
}
employees.remove(at: x)
```

⛔ 如果我们从方法签名中省略 `at` 这个词，读者可能会以为该方法是搜索并移除一个等于 `x` 的元素，而不是使用 `x` 来指示要移除的元素的位置。

```swift
employees.remove(x) // unclear: are we removing x?
```

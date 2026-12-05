# 选择有助于文档的参数名称

选择有助于编写文档的参数名称。

## 概述

即使参数名称不会出现在函数或方法的使用处，它们也起着重要的解释作用。

参数名称出现在函数或方法的声明中：

```swift
func move(from **start**: Point, to **end**: Point)
```

选择这些名称时，要让文档易于阅读。

✅ 例如，这些名称让文档读起来很自然：

```swift
/// Return an `Array` containing the elements of `self`
/// that satisfy `**predicate**`.
func filter(_ **predicate**: (Element) -> Bool) -> [Generator.Element]

/// Replace the given `**subRange**` of elements with `**newElements**`.
mutating func replaceRange(_ **subRange**: Range<Index>, with **newElements**: [E])
```

⛔ 而这些名称则让文档读起来别扭且不合语法：

```swift
/// Return an `Array` containing the elements of `self`
/// that satisfy `**includedInResult**`.
func filter(_ **includedInResult**: (Element) -> Bool) -> [Generator.Element]

/// Replace the **range of elements indicated by `r`** with
/// the contents of `**with**`.
mutating func replaceRange(_ **r**: Range<Index>, **with**: [E])
```

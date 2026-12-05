# 将 bug 与测试关联

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

关联由测试发现或验证的 bug。

## 概述

测试能让开发者证明他们编写的代码按预期工作。如果代码工作不正常，通常会使用 bug 跟踪系统来跟踪修复底层问题所需的工作。将特定的 bug 与复现它们或验证它们已被修复的测试关联起来，往往很有用。

- Note: 本文中所说的“bug”也可能被称为“issue”。为了避免与测试库中的 ``Issue`` 类型混淆，本文统一将它们称为“bug”。

## 将 bug 与测试关联

要将 bug 与测试关联，请使用以下函数之一：
- ``Trait/bug(_:_:)``
- ``Trait/bug(_:id:_:)-10yf5``
- ``Trait/bug(_:id:_:)-3vtpl``

这些函数的第一个参数是一个 URL，表示该 bug 在其 bug 跟踪系统中的位置：

```swift
@Test("Food truck engine works", .bug("https://www.example.com/issues/12345"))
func engineWorks() async {
  var foodTruck = FoodTruck()
  await foodTruck.engine.start()
  #expect(foodTruck.engine.isRunning)
}
```

除了 URL 之外，你也可以指定该 bug 在其 bug 跟踪系统中的*唯一标识符*，或者用它来代替 URL：

```swift
@Test(
  "Food truck engine works",
  .bug(id: "12345"),
  .bug("https://www.example.com/issues/67890", id: 67890)
)
func engineWorks() async {
  var foodTruck = FoodTruck()
  await foodTruck.engine.start()
  #expect(foodTruck.engine.isRunning)
}
```

bug 的 URL 以字符串形式传递，并且必须能够按照 [RFC&nbsp;3986](https://www.ietf.org/rfc/rfc3986.txt) 进行解析。bug 的唯一标识符可以以整数或字符串的形式传递。关于测试库可识别的格式的更多信息，请参阅 <doc:BugIdentifiers>。

## 为关联的 bug 添加标题

bug 的唯一标识符或 URL 可能不足以唯一且清晰地标识与测试关联的 bug。bug 跟踪系统普遍为 bug 提供一个“标题”字段，而测试库无法看到这个字段。要将 bug 的标题添加到测试中，请将它放在 bug 的唯一标识符或 URL 之后：

```swift
@Test(
  "Food truck has napkins",
  .bug(id: "12345", "Forgot to buy more napkins")
)
func hasNapkins() async {
  ...
}
```

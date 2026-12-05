# 为测试添加注释

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

添加注释，为测试提供有用的信息。

## 概述

为代码添加注释通常很有用，可以：

- 提供有关代码用途的上下文或背景信息
- 解释复杂代码是如何实现的
- 包含可能有助于诊断问题的细节

测试代码也不例外，同样可以从解释性的代码注释中受益，但测试问题往往显示在无法看到测试源代码的地方，例如持续集成（CI）界面或日志文件中。

在这些场景中看到与测试相关的注释，有助于更快地诊断问题。可以为测试声明添加注释，测试库会在记录问题时自动捕获并显示这些注释。

## 为测试添加代码注释

要为测试或套件添加注释，请在其 `@Test` 或 `@Suite` 特性之前紧挨着编写一条普通的 Swift 代码注释：

```swift
// Assumes the standard lunch menu includes a taco
@Test func lunchMenu() {
  let foodTruck = FoodTruck(
    menu: .lunch,
    ingredients: [.tortillas, .cheese]
  )
  #expect(foodTruck.menu.contains { $0 is Taco })
}
```

注释 `// Assumes the standard lunch menu includes a taco` 会被添加到该测试上。

支持以下几种语言注释风格：

| 语法 | 风格 |
|-|-|
| `// ...` | 行注释 |
| `/// ...` | 文档行注释 |
| `/* ... */` | 块注释 |
| `/** ... */` | 文档块注释 |

### 注释格式

从源代码注释自动添加的测试注释会保留其原始格式，包括 `//` 或 `/**` 之类的前缀。这是因为在某些情况下，注释的空白和格式可能是有意义的，或者有助于理解注释——例如，当注释中包含示例代码片段或图示时。

<!-- FIXME: Uncomment this section if/when the `.comment(...)` trait is promoted
  to non-experimental SPI

## 以编程方式添加注释

为了更精确地控制注释的内容，可以通过将注释显式指定为 `@Test` 特性的 trait 参数，以编程方式为测试添加注释。以编程方式添加注释可以更精确地控制注释的内容或格式。它还允许开发者在一处定义注释，并在多个测试中引用，从而有助于减少重复。

要以编程方式为测试添加注释，请使用 ``Trait/comment(_:)`` 函数并指定一个注释字符串：

```swift
@Test(.comment("Assumes the standard lunch menu includes a taco"))
func lunchMenu() {
  ...
}
``` -->

## 有效地使用测试注释

与普通代码一样，测试上的注释通常在以下情况下最有用：

- 补充通过阅读代码无法轻易看出的信息
- 提供有关测试的操作方式或编写动机的有用信息

如果某个测试与某个 bug 或 issue 相关，可以考虑使用 ``Bug`` trait 来代替注释。更多信息请参阅 <doc:AssociatingBugs>。

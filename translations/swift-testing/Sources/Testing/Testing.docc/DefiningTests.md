# 定义测试函数

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

定义一个测试函数，以验证代码是否正常工作。

## 概述

为 Swift 包或项目定义测试函数非常简单。

### 导入测试库

要导入测试库，请将以下内容添加到包含该测试的 Swift 源文件中：

```swift
import Testing
```

- Note: 只应将测试库导入到测试 target 或专供测试 target 使用的库中。不支持也不建议将测试库导入到用于分发的 target 中，例如应用、应用库或可执行 target。在为发布版本构建时，测试函数不会从二进制文件中剥离，因此任何检查包含测试函数的构建产品的人，都可能看到测试的逻辑和测试夹具。

### 声明测试函数

要声明测试函数，请编写一个不接受任何参数的 Swift 函数声明，然后在其名称前加上 `@Test` 特性：

```swift
@Test func foodTruckExists() {
  // Test logic goes here.
}
```

这个测试函数可以位于文件作用域中，也可以位于某个类型中。包含测试函数的类型会自动成为一个*测试套件*，并且可以选择用 `@Suite` 特性对其进行标注。关于套件的更多信息，请参阅 <doc:OrganizingTests>。

注意，虽然这个函数是一个有效的测试函数，但它实际上并不执行任何操作，也不测试任何代码。要在测试函数中检查预期的值和结果，请向测试函数中添加[预期](doc:Expectations)。

### 自定义测试的名称

要自定义测试函数在 IDE 或命令行中显示的名称，请将一个字符串字面量作为参数传给 `@Test` 特性：

```swift
@Test("Food truck exists") func foodTruckExists() { ... }
```

要进一步自定义测试函数的外观和行为，请使用 ``Trait/tags(_:)`` 等 [trait](doc:Traits)。

### 编写并发测试或抛出测试

与其他 Swift 函数一样，测试函数可以标记为 `async` 和 `throws`，分别表示它们是并发的或会抛出错误的。如果某个测试只有在主 actor 的执行上下文中（即从进程的主线程）运行才安全，可以为它标注 `@MainActor`：

```swift
@Test @MainActor func foodTruckExists() async throws { ... }
```

### 限制测试的可用性

如果某个测试函数只能在较新版本的操作系统或 Swift 语言上运行，请在声明它时使用 `@available` 特性。当测试因可用性受限而无法运行时，测试库会将其报告为已跳过。使用 `@available` 特性的 `message` 参数，可以附带一条消息来说明该测试无法运行的原因：

```swift
@available(macOS 11.0, *)
@available(swift, introduced: 8.0, message: "Requires Swift 8.0 features to run")
@Test func foodTruckExists() { ... }
```

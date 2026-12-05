# 启用和禁用测试

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023-2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

在单个测试运行之前，有条件地启用或禁用它。

## 概述

通常，一个测试只适用于特定的情况。例如，你可能想编写一个只在具备特定硬件能力的设备上运行的测试，或者一个执行与区域设置相关的操作的测试。测试库允许你为测试添加 trait，使运行器在这些条件不满足时自动跳过它们。

- Note: 在测试过程中，一个条件可能会被多次求值。

### 禁用测试

如果你需要无条件地禁用某个测试，请使用 ``Trait/disabled(_:sourceLocation:)`` 函数。假设有以下测试函数：

```swift
@Test("Food truck sells burritos")
func sellsBurritos() async throws { ... }
```

在测试的显示名称*之后*添加该 trait：

```swift
@Test("Food truck sells burritos", .disabled())
func sellsBurritos() async throws { ... }
```

现在，该测试将始终被跳过。

你还可以为该 trait 添加一条注释，以便运行器在跳过该测试时将其显示在输出中：

```swift
@Test("Food truck sells burritos", .disabled("We only sell Thai cuisine"))
func sellsBurritos() async throws { ... }
```

### 有条件地启用或禁用测试

有时，只在满足某个条件时才启用测试是合理的。考虑以下测试函数：

```swift
@Test("Ice cream is cold")
func isCold() async throws { ... }
```

如果当前是冬天，那么冰淇淋大概不会有售，这个测试就会失败。因此，只在当前是夏天时才启用它是合理的。你可以使用 ``Trait/enabled(if:_:sourceLocation:)`` 有条件地启用测试：

```swift
@Test("Ice cream is cold", .enabled(if: Season.current == .summer))
func isCold() async throws { ... }
```

你也可以有条件地*禁用*测试，并组合多个条件：

```swift
@Test(
  "Ice cream is cold",
  .enabled(if: Season.current == .summer),
  .disabled("We ran out of sprinkles")
)
func isCold() async throws { ... }
```

如果某个测试是因为一个有对应 bug 报告的问题而被禁用的，你可以使用以下函数之一来表明该测试与该 bug 报告之间的关系：

- ``Trait/bug(_:_:)``
- ``Trait/bug(_:id:_:)-10yf5``
- ``Trait/bug(_:id:_:)-3vtpl``

例如，下面的测试由于编号为 `"12345"` 的 bug 而无法运行：

```swift
@Test(
  "Ice cream is cold",
  .enabled(if: Season.current == .summer),
  .disabled("We ran out of sprinkles"),
  .bug(id: "12345")
)
func isCold() async throws { ... }
```

如果一个测试应用了多个条件，那么这些条件必须*全部*通过，测试才会运行。否则，测试会将第一个未通过的条件记为跳过该测试的原因。

### 处理复杂的条件

如果条件很复杂，可以考虑将其提取到一个辅助函数中，以提高可读性：

```swift
func allIngredientsAvailable(for food: Food) -> Bool { ... }

@Test(
  "Can make sundaes",
  .enabled(if: Season.current == .summer),
  .enabled(if: allIngredientsAvailable(for: .sundae))
)
func makeSundae() async throws { ... }
```

### 在测试开始后结束测试

如果某个测试正在运行，而你判断它无法完成、应当提前结束且不算失败，请使用 ``Test/cancel(_:sourceLocation:)`` 取消该测试：

```swift
@Test("Can make sundaes")
func makeSundae() throws {
  guard let iceCreamMaker = IceCreamMaker() else {
    try Test.cancel("The ice cream maker isn't working right now")
  }
  ...
}
```

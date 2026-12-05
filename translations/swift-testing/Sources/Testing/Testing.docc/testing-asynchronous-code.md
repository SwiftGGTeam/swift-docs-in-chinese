# 测试异步代码

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

验证你的代码是否会让预期的事件发生。

## 概述

测试库与 Swift 并发相集成，这意味着在许多情况下，你可以使用标准的 Swift 特性来测试异步代码。将测试函数标记为 `async`，并在函数体中对所有异步交互使用 `await`：

```swift
@Test func priceLookupYieldsExpectedValue() async {
  let mozarellaPrice = await unitPrice(for: .mozarella)
  #expect(mozarellaPrice == 3)
}
```

在更复杂的情况下，你可以使用 ``Confirmation`` 来检测预期的事件是否发生。

### 确认某个事件发生

在异步测试函数中调用 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-5mqz2``，为预期的事件创建一个 `Confirmation`。在尾随闭包参数中调用被测试的代码。Swift Testing 会将一个 `Confirmation` 作为参数传给该闭包；当你要测试的事件发生时，在被测试代码的事件处理程序中把它当作函数来调用：

```swift
@Test("OrderCalculator successfully calculates subtotal for no pizzas")
func subtotalForNoPizzas() async {
  let calculator = OrderCalculator()
  await confirmation() { confirmation in
    calculator.successHandler = { _ in confirmation() }
    _ = await calculator.subtotal(for: PizzaToppings(bases: []))
  }
}
```

如果你预期该事件会发生不止一次，请将 `expectedCount` 参数设置为预期发生的次数。如果测试期间事件发生的次数与预期次数一致，测试就会通过，否则测试失败。

如果事件发生的确切次数可能随时间变化或者是随机的，你也可以向 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-l3il`` 传入一个区间：

```swift
@Test("Customers bought sandwiches")
func boughtSandwiches() async {
  await confirmation(expectedCount: 0 ..< 1000) { boughtSandwich in
    var foodTruck = FoodTruck()
    foodTruck.orderHandler = { order in
      if order.contains(.sandwich) {
        boughtSandwich()
      }
    }
    await FoodTruck.operate()
  }
}
```

在这个示例中，点三明治的顾客可能有零个，也可能最多有（但不包括）1,000 个。任何包含显式下界的[区间表达式](https://developer.apple.com/documentation/swift/rangeexpression)都可以使用：

| 区间表达式 | 用途 |
|-|-|
| `1...` | 事件必须*至少*发生一次 |
| `5...` | 事件必须*至少*发生五次 |
| `1 ... 5` | 事件必须至少发生一次，但不超过五次 |
| `0 ..< 100` | 事件可以发生也可以不发生，但*不得*超过 99 次 |

### 确认某个事件不会发生

要验证某个特定事件在测试期间不会发生，请创建一个预期次数为 `0` 的 `Confirmation`：

```swift
@Test func orderCalculatorEncountersNoErrors() async {
  let calculator = OrderCalculator()
  await confirmation(expectedCount: 0) { confirmation in
    calculator.errorHandler = { _ in confirmation() }
    calculator.subtotal(for: PizzaToppings(bases: []))
  }
}
```

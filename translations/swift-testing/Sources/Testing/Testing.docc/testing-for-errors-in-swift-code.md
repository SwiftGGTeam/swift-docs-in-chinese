# 测试 Swift 代码中的错误

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

确保你的代码按你预期的方式处理错误。

## 概述

为你的代码编写测试，验证代码在哪些条件下抛出错误，又在哪些条件下不抛出错误而正常返回。请使用 ``expect(_:_:sourceLocation:)`` 和 ``require(_:_:sourceLocation:)-5l63q`` 宏中用于检查错误的重载。

### 验证代码会抛出预期的错误

创建一个标记为 `throws` 的测试函数，并使用 `try` 调用被测试的代码。如果代码抛出错误，测试就会失败。

要检查被测试的代码是否抛出特定的错误，或者要在代码抛出错误后继续执行较长的测试函数，请将该错误作为 ``expect(throws:_:sourceLocation:performing:)-7du1h`` 的第一个参数传入，并传入一个调用被测试代码的闭包：

```swift
@Test func cannotAddToppingToPizzaBeforeStartOfList() {
  var order = PizzaToppings(bases: [.calzone, .deepCrust])
  #expect(throws: PizzaToppings.Error.outOfRange) {
    try order.add(topping: .mozarella, toPizzasIn: -1..<0)
  }
}
```

如果闭包执行完毕而没有抛出错误，测试库就会记录一个问题。``expect(_:_:sourceLocation:)`` 的其他重载让你可以测试代码是否抛出给定类型的错误，或者是否满足任意的布尔测试。如果代码没有抛出预期的错误，``require(_:_:sourceLocation:)-5l63q`` 的类似重载会停止运行你的测试。

### 验证代码会抛出任意错误

要检查被测试的代码是否抛出任意类型的错误，请将 `(any Error).self` 作为第一个参数传给 ``expect(throws:_:sourceLocation:performing:)-1hfms`` 或 ``require(throws:_:sourceLocation:performing:)-7n34r``：

```swift
@Test func cannotAddToppingToPizzaBeforeStartOfList() {
  var order = PizzaToppings(bases: [.calzone, .deepCrust])
  #expect(throws: (any Error).self) {
    try order.add(topping: .mozarella, toPizzasIn: -1..<0)
  }
}
```

### 验证代码不会抛出错误

抛出错误的测试函数会失败，这通常足以测试被测试的代码不会抛出错误。如果你需要将抛出的错误记录为问题，而又不停止测试函数，请将该错误与 `Never` 进行比较：

```swift
@Test func canAddToppingToPizzaInPositionZero() throws {
  var order = PizzaToppings(bases: [.thinCrust, .thinCrust])
  #expect(throws: Never.self) {
    try order.add(topping: .caper, toPizzasIn: 0..<1)
  }
  let toppings = try order.toppings(forPizzaAt: 0)
  #expect(toppings == [.caper])
}
```

如果闭包抛出了*任何*错误，测试库都会记录一个问题。如果你需要在代码抛出错误时停止测试，请将该代码直接内联写在测试函数中，而不是将其包裹在对 ``expect(throws:_:sourceLocation:performing:)-7du1h`` 的调用中。

## 检查代码抛出的错误

当你使用 `#expect(throws:)` 或 `#require(throws:)` 并且错误与预期相符时，该错误会被返回给调用方，以便你进行额外的验证。如果因为没有抛出错误或者抛出了不同类型的错误而导致预期失败，`#expect(throws:)` 会返回 `nil`：

```swift
@Test func cannotAddMarshmallowsToPizza() throws {
  let error = #expect(throws: PizzaToppings.InvalidToppingError.self) {
    try Pizza.current.add(topping: .marshmallows)
  }
  #expect(error?.topping == .marshmallows)
  #expect(error?.reason == .dessertToppingOnly)
}
```

如果你不确定会抛出什么类型的错误，请传入 `(any Error).self`。

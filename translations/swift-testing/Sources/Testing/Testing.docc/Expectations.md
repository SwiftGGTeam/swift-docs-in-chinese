# 预期与确认

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023–2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

在测试中检查预期的值、结果以及异步事件。

## 概述

使用 ``expect(_:_:sourceLocation:)`` 和 ``require(_:_:sourceLocation:)-5l63q`` 宏来验证预期的结果。为了验证某个错误被抛出或*未*被抛出，测试库提供了这些宏的多个重载供你使用。更多信息请参阅 <doc:testing-for-errors-in-swift-code>。

使用 ``Confirmation`` 来确认某个无法直接通过预期进行检查的异步事件的发生。更多信息请参阅 <doc:testing-asynchronous-code>。

### 验证代码的结果

要验证你的代码是否产生了预期的值，请使用 ``expect(_:_:sourceLocation:)``。这个宏会捕获你传入的表达式，并在代码不满足预期时提供详细的信息。

```swift
@Test func calculatingOrderTotal() {
  let calculator = OrderCalculator()
  #expect(calculator.total(of: [3, 3]) == 7)
  // Prints "Expectation failed: calculator.total(of: [3, 3]) == 7"
}
```

``expect(_:_:sourceLocation:)`` 失败后，你的测试会继续运行。如果要在代码不满足某项要求时停止测试，请改用 ``require(_:_:sourceLocation:)-5l63q``：

```swift
@Test func returningCustomerRemembersUsualOrder() throws {
  let customer = try #require(Customer(id: 123))
  // The test runner doesn't reach this line if the customer is nil.
  #expect(customer.usualOrder.countOfItems == 2)
}
```

当你的代码未能满足要求时，``require(_:_:sourceLocation:)-5l63q`` 会抛出一个 ``ExpectationFailedError`` 实例。

## Topics

### 检查预期

- ``expect(_:_:sourceLocation:)``
- ``require(_:_:sourceLocation:)-5l63q``
- ``require(_:_:sourceLocation:)-6w9oo``

### 检查是否抛出错误

- <doc:testing-for-errors-in-swift-code>
- ``expect(throws:_:sourceLocation:performing:)-1hfms``
- ``expect(throws:_:sourceLocation:performing:)-7du1h``
- ``expect(_:sourceLocation:performing:throws:)``
- ``require(throws:_:sourceLocation:performing:)-7n34r``
- ``require(throws:_:sourceLocation:performing:)-4djuw``
- ``require(_:sourceLocation:performing:throws:)``

### 检查进程如何退出

- <doc:exit-testing>
- ``expect(processExitsWith:observing:_:sourceLocation:performing:)``
- ``require(processExitsWith:observing:_:sourceLocation:performing:)``
- ``ExitStatus``
- ``ExitTest``

### 确认异步事件的发生

- <doc:testing-asynchronous-code>
- ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-5mqz2``
- ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-l3il``
- ``Confirmation``

### 获取已检查预期的相关信息

- ``Expectation``
- ``ExpectationFailedError``

### 表示源代码位置

- ``SourceLocation``
<!-- - ``sourceLocation()`` -->
<!-- - ``SourceContext`` -->
<!-- - ``Backtrace`` -->

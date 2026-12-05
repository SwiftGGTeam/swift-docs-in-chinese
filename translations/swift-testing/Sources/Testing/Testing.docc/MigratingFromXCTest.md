# 从 XCTest 迁移测试

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023-2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

<!-- NOTE: The voice of this document is directed at the second person ("you")
because it provides instructions the reader must follow directly. -->

迁移使用 XCTest 编写的现有测试方法或测试类。

## 概述

测试库提供了 XCTest 的大部分相同功能，但使用自己的语法来声明测试函数和类型。在这里，你将了解如何将基于 XCTest 的内容转换为使用测试库。

### 导入测试库

XCTest 和测试库由不同的模块提供。不要导入 XCTest 模块，而是导入 Testing 模块：

@Row {
  @Column {
    ```swift
    // Before
    import XCTest
    ```
  }
  @Column {
    ```swift
    // After
    import Testing
    ```
  }
}

同一个源文件中既可以包含使用 XCTest 编写的测试，也可以包含使用测试库编写的其他测试。如果源文件中混合了这两类测试内容，请同时导入 XCTest 和 Testing。

### 使用 Swift Testing 与 XCTest 之间的互操作性

你可以利用互操作性在 XCTest 测试和 Swift Testing 测试之间共享测试辅助工具。互操作性是一项让 XCTest 的断言能够在 Swift Testing 中使用、让 Swift Testing 的预期能够在 XCTest 中使用的特性。

例如，你可以在 XCTest 中将 [`XCTAssert()`](https://developer.apple.com/documentation/xctest/1500669-xctassert) 替换为 ``expect(_:_:sourceLocation:)``，立即获得 Swift Testing 带来的好处。与此同时，你可以按照自己的节奏，渐进式地将其余的测试基础设施迁移到 Swift Testing。

```swift
class UniqueElementsTests: XCTestCase {
  func testDups() {
    // This test is expected to fail.
    assertUnique([1, 2, 1])
  }
}

@Test func `Duplicate elements`() {
  // Without interoperability the test passes despite the `XCTAssertEqual` failure in the helper.
  // With interoperability, the test fails.
  assertUnique([1, 2, 1])
}

func assertUnique(_ elements: [Int]) {
  XCTAssertEqual(Set(elements).count, elements.count)

  // With interoperability you can safely replace `XCTAssertEqual` with `#expect`.
  // The replacement is: `#expect(Set(elements).count == elements.count)`.
}
```

*跨库问题*是指在 Swift Testing 测试用例中由 XCTest 断言产生的问题，或在 XCTest 测试用例中由 Swift Testing 预期产生的问题。

在上面的例子中，`assertUnique` 封装了 [`XCTAssertEqual()`](https://developer.apple.com/documentation/xctest/xctassertequal(_:_:_:file:line:))。因此，在 `Duplicate elements` 这个 Swift Testing 测试用例中调用 `assertUnique`，会产生一个*来自 XCTest 的跨库问题*。

### 选择互操作模式

互操作性有多种模式，用于控制 Swift Testing 如何报告跨库问题：

- term `none`：互操作性关闭。Swift Testing 和 XCTest 会忽略跨库问题。
- term `limited`：来自 Swift Testing 的跨库问题保持其原有的严重程度。来自 XCTest 的跨库问题作为警告报告，并附带现代化提示。
- term `complete`：所有跨库问题都保持其原有的严重程度。来自 XCTest 的跨库问题会附带现代化提示。
- term `strict`：来自 Swift Testing 的跨库问题保持其原有的严重程度。来自 XCTest 的跨库问题通过 [`fatalError()`](https://developer.apple.com/documentation/swift/fatalerror(_:file:line:)) 报告。

默认的互操作模式取决于你的工具链以及你的包中声明的 `swift-tools-version`。

| 工具链版本 | `swift-tools-version` | 默认互操作模式 |
| ----------------- | --------------------- | ----------------------------- |
| <6.4              | 任意                  | `none`                        |
| >=6.4             | <6.4                  | `limited`                     |
| >=6.4             | >=6.4                 | `complete`                    |

要显式选择互操作模式，请在运行测试之前将环境变量 `SWIFT_TESTING_XCTEST_INTEROP_MODE` 设置为该模式的名称。

在 `limited`、`complete` 和 `strict` 互操作模式下，来自 Swift Testing 的跨库问题会保持其原有的严重程度。因此，在下面的例子中，测试失败消息是 `❌ "Interop failure"`——只有在互操作模式为 `none` 时例外，此时不会有测试失败消息。

```swift
// Cross-library issues from Swift Testing
class InteropTests: XCTestCase {
  func testInterop() {
    Issue.record("Interop failure")
  }
}
```

使用 `complete` 模式可以确保来自 XCTest 的跨库问题保持其原有的严重程度。

```swift
// Cross-library issues from XCTest
@Test func `Test Interop`() {
  XCTFail("Interop failure")
}
```

| 互操作模式 | 测试失败消息 |
| --------------------- | ----------------------------------------------- |
| `none`                | 无消息                                          |
| `limited`             | ⚠️ "Interop failure", ⚠️ Replace XCTest API ... |
| `complete`            | ❌ "Interop failure", ⚠️ Replace XCTest API ... |
| `strict`              | `fatalError`: Replace XCTest API ...            |

### 转换测试类

XCTest 将相关的测试方法组织在测试类中：这些类继承自 [XCTest](https://developer.apple.com/documentation/xctest) 框架提供的 [`XCTestCase`](https://developer.apple.com/documentation/xctest/xctestcase) 类。测试库并不要求测试函数是类型的实例成员。相反，它们可以是*自由*函数或*全局*函数，也可以是类型的 `static` 或 `class` 成员。

如果你想将测试函数组织在一起，可以把它们放到一个 Swift 类型中。测试库将这样的类型称为*套件*。这些类型*不*需要是类，也不继承自 `XCTestCase`。

要将 `XCTestCase` 的子类转换为套件，请移除对 `XCTestCase` 的遵循。通常还建议使用 Swift 结构体或 actor 来代替类，因为这能让 Swift 编译器更好地保证并发安全：

@Row {
  @Column {
    ```swift
    // Before
    class FoodTruckTests: XCTestCase {
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    struct FoodTruckTests {
      ...
    }
    ```
  }
}

关于套件以及如何声明和自定义套件的更多信息，请参阅 <doc:OrganizingTests>。

### 转换 setup 和 teardown 函数

在 XCTest 中，可以使用 [`setUp()`](https://developer.apple.com/documentation/xctest/xctest/3856481-setup) 和 [`tearDown()`](https://developer.apple.com/documentation/xctest/xctest/3856482-teardown) 系列函数，安排代码在测试之前和之后运行。使用测试库编写测试时，请改为实现 `init()` 和/或 `deinit`：

@Row {
  @Column {
    ```swift
    // Before
    class FoodTruckTests: XCTestCase {
      var batteryLevel: NSNumber!
      override func setUp() async throws {
        batteryLevel = 100
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    struct FoodTruckTests {
      var batteryLevel: NSNumber
      init() async throws {
        batteryLevel = 100
      }
      ...
    }
    ```
  }
}

`async` 和 `throws` 的使用是可选的。如果需要执行 teardown，请将测试套件声明为类或 actor 而不是结构体，并实现 `deinit`：

@Row {
  @Column {
    ```swift
    // Before
    class FoodTruckTests: XCTestCase {
      var batteryLevel: NSNumber!
      override func setUp() async throws {
        batteryLevel = 100
      }
      override func tearDown() {
        batteryLevel = 0 // drain the battery
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    final class FoodTruckTests {
      var batteryLevel: NSNumber
      init() async throws {
        batteryLevel = 100
      }
      deinit {
        batteryLevel = 0 // drain the battery
      }
      ...
    }
    ```
  }
}

<!--
- Bug: `deinit` cannot be asynchronous or throwing, unlike `tearDown()`.
  ((103616215)[rdar://103616215])
-->

### 转换测试方法

测试库将单个测试表示为函数，这与 XCTest 中的表示方式类似。然而，声明测试函数的语法有所不同。在 XCTest 中，测试方法必须是测试类的成员，并且其名称必须以 `test` 开头。测试库并不要求测试函数具有任何特定的名称。相反，它通过是否存在 `@Test` 特性来识别测试函数：

@Row {
  @Column {
    ```swift
    // Before
    class FoodTruckTests: XCTestCase {
      func testEngineWorks() { ... }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    struct FoodTruckTests {
      @Test func engineWorks() { ... }
      ...
    }
    ```
  }
}

与 XCTest 一样，测试库允许将测试函数标记为 `async`、`throws` 或 `async`-`throws`，并允许将其隔离到某个全局 actor（例如通过使用 `@MainActor` 特性）。

- Note: XCTest 默认在主 actor 上运行同步测试方法，而测试库会在任意任务上运行所有测试函数。如果某个测试函数必须在主线程上运行，请使用 `@MainActor` 将其隔离到主 actor，或者在对 [`MainActor.run(resultType:body:)`](https://developer.apple.com/documentation/swift/mainactor/run(resulttype:body:)) 的调用中运行对线程敏感的代码。

关于测试函数以及如何声明和自定义测试函数的更多信息，请参阅 <doc:DefiningTests>。

### 检查预期的值和结果

XCTest 使用一组大约 40 个函数来断言测试要求。这些函数统称为 [`XCTAssert()`](https://developer.apple.com/documentation/xctest/1500669-xctassert)。测试库提供了两个替代品：``expect(_:_:sourceLocation:)`` 和 ``require(_:_:sourceLocation:)-5l63q``。它们的行为都与 `XCTAssert()` 类似，区别在于 ``require(_:_:sourceLocation:)-5l63q`` 会在条件不满足时抛出错误：

@Row {
  @Column {
    ```swift
    // Before
    func testEngineWorks() throws {
      let engine = FoodTruck.shared.engine
      XCTAssertNotNil(engine.parts.first)
      XCTAssertGreaterThan(engine.batteryLevel, 0)
      try engine.start()
      XCTAssertTrue(engine.isRunning)
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func engineWorks() throws {
      let engine = FoodTruck.shared.engine
      try #require(engine.parts.first != nil)
      #expect(engine.batteryLevel > 0)
      try engine.start()
      #expect(engine.isRunning)
    }
    ```
  }
}

### 检查可选值

XCTest 还有一个函数 [`XCTUnwrap()`](https://developer.apple.com/documentation/xctest/3380195-xctunwrap)，它会检查可选值是否为 `nil`，如果是则抛出错误。使用测试库时，你可以将 ``require(_:_:sourceLocation:)-6w9oo`` 与可选表达式结合使用来解包它们：

@Row {
  @Column {
    ```swift
    // Before
    func testEngineWorks() throws {
      let engine = FoodTruck.shared.engine
      let part = try XCTUnwrap(engine.parts.first)
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func engineWorks() throws {
      let engine = FoodTruck.shared.engine
      let part = try #require(engine.parts.first)
      ...
    }
    ```
  }
}

### 记录问题

XCTest 有一个函数 [`XCTFail()`](https://developer.apple.com/documentation/xctest/1500970-xctfail)，它会使测试立即且无条件地失败。当语言的语法无法使用 `XCTAssert()` 函数时，这个函数很有用。要使用测试库记录一个无条件的问题，请使用 ``Issue/record(_:severity:sourceLocation:)`` 函数：

@Row {
  @Column {
    ```swift
    // Before
    func testEngineWorks() {
      let engine = FoodTruck.shared.engine
      guard case .electric = engine else {
        XCTFail("Engine is not electric")
        return
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func engineWorks() {
      let engine = FoodTruck.shared.engine
      guard case .electric = engine else {
        Issue.record("Engine is not electric")
        return
      }
      ...
    }
    ```
  }
}

下表列出了各种 [`XCTAssert()`](https://developer.apple.com/documentation/xctest/1500669-xctassert) 函数及其在测试库中的对应写法：

| XCTest | Swift Testing |
|-|-|
| `XCTAssert(x)`, `XCTAssertTrue(x)` | `#expect(x)` |
| `XCTAssertFalse(x)` | `#expect(!x)` |
| `XCTAssertNil(x)` | `#expect(x == nil)` |
| `XCTAssertNotNil(x)` | `#expect(x != nil)` |
| `XCTAssertEqual(x, y)` | `#expect(x == y)` |
| `XCTAssertNotEqual(x, y)` | `#expect(x != y)` |
| `XCTAssertIdentical(x, y)` | `#expect(x === y)` |
| `XCTAssertNotIdentical(x, y)` | `#expect(x !== y)` |
| `XCTAssertGreaterThan(x, y)` | `#expect(x > y)` |
| `XCTAssertGreaterThanOrEqual(x, y)` | `#expect(x >= y)` |
| `XCTAssertLessThanOrEqual(x, y)` | `#expect(x <= y)` |
| `XCTAssertLessThan(x, y)` | `#expect(x < y)` |
| `XCTAssertThrowsError(try f())` | `#expect(throws: (any Error).self) { try f() }` |
| `XCTAssertThrowsError(try f()) { error in … }` | `let error = #expect(throws: (any Error).self) { try f() }` |
| `XCTAssertNoThrow(try f())` | `#expect(throws: Never.self) { try f() }` |
| `try XCTUnwrap(x)` | `try #require(x)` |
| `XCTFail("…")` | `Issue.record("…")` |

测试库没有提供与 [`XCTAssertEqual(_:_:accuracy:_:file:line:)`](https://developer.apple.com/documentation/xctest/3551607-xctassertequal) 等价的功能。要在指定精度内比较两个数值，请使用 [swift-numerics](https://github.com/apple/swift-numerics) 中的 `isApproximatelyEqual()`。

### 在测试失败后继续或停止

`XCTestCase` 子类的实例可以将其 [`continueAfterFailure`](https://developer.apple.com/documentation/xctest/xctestcase/1496260-continueafterfailure) 属性设置为 `false`，使测试在发生失败后停止运行。XCTest 会在失败发生时抛出一个 Objective-C 异常，以此停止受影响的测试。

- Note: 在非 Apple 平台上使用 [swift-corelibs-xctest](https://github.com/swiftlang/swift-corelibs-xctest) 库时，`continueAfterFailure` 并未得到完全支持。

异常穿过 Swift 栈帧被抛出时的行为是未定义的。如果异常穿过一个 `async` Swift 函数被抛出，通常会导致进程异常终止，从而使其他测试无法运行。

测试库不使用异常来停止测试函数。请改用 ``require(_:_:sourceLocation:)-5l63q`` 宏，它会在失败时抛出一个 Swift 错误：

@Row {
  @Column {
    ```swift
    // Before
    func testTruck() async {
      continueAfterFailure = false
      XCTAssertTrue(FoodTruck.shared.isLicensed)
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func truck() throws {
      try #require(FoodTruck.shared.isLicensed)
      ...
    }
    ```
  }
}

无论是使用 `continueAfterFailure` 还是 ``require(_:_:sourceLocation:)-5l63q``，在失败的测试方法或测试函数之后，其他测试都会继续运行。

### 验证异步行为

XCTest 有一个类 [`XCTestExpectation`](https://developer.apple.com/documentation/xctest/xctestexpectation)，用于表示某个异步条件。你可以使用构造器或 `XCTestCase` 上的便利方法，创建这个类（或其子类，如 [`XCTKeyPathExpectation`](https://developer.apple.com/documentation/xctest/xctkeypathexpectation)）的实例。当某个预期所表示的条件发生时，开发者会*满足*该预期。与此同时，开发者会使用 [`XCTWaiter`](https://developer.apple.com/documentation/xctest/xctwaiter) 的实例或 `XCTestCase` 上的便利方法，*等待*该预期被满足。

只要有可能，就优先使用 Swift 并发来验证异步条件。例如，如果需要确定某个异步 Swift 函数的结果，可以使用 `await` 等待它。对于接受完成处理程序但不使用 `await` 的函数，可以使用 Swift [续体](https://developer.apple.com/documentation/swift/withcheckedcontinuation(isolation:function:_:))将该调用转换为与 `async` 兼容的调用。

有些测试，尤其是测试异步传递的事件的测试，无法轻易地转换为使用 Swift 并发。测试库提供了一项称为*确认*的功能，可以用来实现这类测试。``Confirmation`` 的实例在函数 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-5mqz2`` 和 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-l3il`` 的作用域内创建和使用。

确认的作用与 XCTest 的预期 API 类似，但它们在等待某个条件被满足时不会阻塞或挂起调用方。相反，要求应当在 `confirmation()` 返回之前被*确认*（相当于*满足*一个预期），否则就会记录一个问题：

@Row {
  @Column {
    ```swift
    // Before
    func testTruckEvents() async {
      let soldFood = expectation(description: "…")
      FoodTruck.shared.eventHandler = { event in
        if case .soldFood = event {
          soldFood.fulfill()
        }
      }
      await Customer().buy(.soup)
      await fulfillment(of: [soldFood])
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func truckEvents() async {
      await confirmation("…") { soldFood in
        FoodTruck.shared.eventHandler = { event in
          if case .soldFood = event {
            soldFood()
          }
        }
        await Customer().buy(.soup)
      }
      ...
    }
    ```
  }
}

默认情况下，`XCTestExpectation` 期望恰好被满足一次；如果它未被满足或被满足了不止一次，就会在当前测试中记录一个问题。`Confirmation` 的行为相同，默认期望恰好被确认一次。你可以通过设置预期的 [`expectedFulfillmentCount`](https://developer.apple.com/documentation/xctest/xctestexpectation/2806572-expectedfulfillmentcount) 属性来配置它应被满足的次数；出于同样的目的，你也可以为 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-5mqz2`` 的 `expectedCount` 参数传入一个值。

`XCTestExpectation` 有一个属性 [`assertForOverFulfill`](https://developer.apple.com/documentation/xctest/xctestexpectation/2806575-assertforoverfulfill)，当它被设置为 `false` 时，允许预期被满足的次数超过预期次数而不会导致测试失败。使用确认时，你可以向 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-l3il`` 传入一个范围作为其预期次数，以表明它必须被确认*至少*若干次：

@Row {
  @Column {
    ```swift
    // Before
    func testRegularCustomerOrders() async {
      let soldFood = expectation(description: "…")
      soldFood.expectedFulfillmentCount = 10
      soldFood.assertForOverFulfill = false
      FoodTruck.shared.eventHandler = { event in
        if case .soldFood = event {
          soldFood.fulfill()
        }
      }
      for customer in regularCustomers() {
        await customer.buy(customer.regularOrder)
      }
      await fulfillment(of: [soldFood])
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func regularCustomerOrders() async {
      await confirmation(
        "…",
        expectedCount: 10...
      ) { soldFood in
        FoodTruck.shared.eventHandler = { event in
          if case .soldFood = event {
            soldFood()
          }
        }
        for customer in regularCustomers() {
          await customer.buy(customer.regularOrder)
        }
      }
      ...
    }
    ```
  }
}

任何具有下界的范围表达式（即其类型同时遵循 [`RangeExpression<Int>`](https://developer.apple.com/documentation/swift/rangeexpression) 和 [`Sequence<Int>`](https://developer.apple.com/documentation/swift/sequence)）都可以与 ``confirmation(_:expectedCount:isolation:sourceLocation:_:)-l3il`` 一起使用。你必须为确认次数指定一个下界，因为如果没有下界，测试库就无法判断在零次确认时是否应当记录问题。

### 控制测试是否运行

使用 XCTest 时，可以抛出 [`XCTSkip`](https://developer.apple.com/documentation/xctest/xctskip) 错误类型来跳过测试函数的剩余部分。此外，还可以使用 [`XCTSkipIf()`](https://developer.apple.com/documentation/xctest/3521325-xctskipif) 和 [`XCTSkipUnless()`](https://developer.apple.com/documentation/xctest/3521326-xctskipunless) 函数，有条件地执行同样的操作。测试库允许开发者使用 ``ConditionTrait`` trait 类型，在测试函数或整个测试套件开始运行之前跳过它。使用该 trait 类型的实例标注测试套件或测试函数，即可控制它是否运行：

@Row {
  @Column {
    ```swift
    // Before
    class FoodTruckTests: XCTestCase {
      func testArepasAreTasty() throws {
        try XCTSkipIf(CashRegister.isEmpty)
        try XCTSkipUnless(FoodTruck.sells(.arepas))
        ...
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Suite(.disabled(if: CashRegister.isEmpty))
    struct FoodTruckTests {
      @Test(.enabled(if: FoodTruck.sells(.arepas)))
      func arepasAreTasty() {
        ...
      }
      ...
    }
    ```
  }
}

如果某个测试正在运行，而你判断它无法完成、应当提前结束且不算失败，请使用 ``Test/cancel(_:sourceLocation:)`` 而不是 [`XCTSkip`](https://developer.apple.com/documentation/xctest/xctskip)，来取消与当前测试关联的任务：

@Row {
  @Column {
    ```swift
    // Before
    func testCashRegister() throws {
      let cashRegister = CashRegister()
      let drawer = cashRegister.open()
      if drawer.isEmpty {
        throw XCTSkip("Cash register is empty")
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func cashRegister() throws {
      let cashRegister = CashRegister()
      let drawer = cashRegister.open()
      if drawer.isEmpty {
        try Test.cancel("Cash register is empty")
      }
      ...
    }
    ```
  }
}

借助互操作性，``Test/cancel(_:sourceLocation:)`` 也可以提前结束 XCTest 测试函数。这让你可以通过测试辅助函数，在不同测试库之间共享取消逻辑：

```swift
func skipIfEmptyRegister() throws {
  let cashRegister = CashRegister()
  let drawer = cashRegister.open()
  if drawer.isEmpty {
    try Test.cancel("Cash register is empty")
  }
}

// XCTest
func testCashRegister() throws {
  try skipIfEmptyRegister()
  ...
}

// Swift Testing
@Test func cashRegister() throws {
  try skipIfEmptyRegister()
  ...
}
```

### 标注已知问题

测试可能存在已知问题，导致它有时或总是无法通过。使用 XCTest 编写时，此类测试可以调用 [`XCTExpectFailure(_:options:failingBlock:)`](https://developer.apple.com/documentation/xctest/3727246-xctexpectfailure)，告诉 XCTest 及其基础设施该问题不应导致测试失败。测试库提供了一个等价的函数，并有同步和异步两种变体：

- ``withKnownIssue(_:isIntermittent:sourceLocation:_:)``
- ``withKnownIssue(_:isIntermittent:isolation:sourceLocation:_:)``

这个函数可以用来将测试的某一部分标注为存在已知问题：

@Row {
  @Column {
    ```swift
    // Before
    func testGrillWorks() async {
      XCTExpectFailure("Grill is out of fuel") {
        try FoodTruck.shared.grill.start()
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func grillWorks() async {
      withKnownIssue("Grill is out of fuel") {
        try FoodTruck.shared.grill.start()
      }
      ...
    }
    ```
  }
}

- Note: XCTest 函数 [`XCTExpectFailure(_:options:)`](https://developer.apple.com/documentation/xctest/3727245-xctexpectfailure) 不接受闭包，并且会影响测试的剩余部分，它在测试库中没有直接的对应物。要将整个测试标记为存在已知问题，请将其主体包装在对 `withKnownIssue()` 的调用中。

如果某个测试可能会间歇性地失败，可以将对 `XCTExpectFailure(_:options:failingBlock:)` 的调用标记为*非严格*的。使用测试库时，请改为指定该已知问题是*间歇性*的：

@Row {
  @Column {
    ```swift
    // Before
    func testGrillWorks() async {
      XCTExpectFailure(
        "Grill may need fuel",
        options: .nonStrict()
      ) {
        try FoodTruck.shared.grill.start()
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func grillWorks() async {
      withKnownIssue(
        "Grill may need fuel",
        isIntermittent: true
      ) {
        try FoodTruck.shared.grill.start()
      }
      ...
    }
    ```
  }
}

调用 `XCTExpectFailure()` 时还可以指定其他选项：

- [`isEnabled`](https://developer.apple.com/documentation/xctest/xctexpectedfailure/options/3726085-isenabled) 可以设置为 `false`，以跳过已知问题匹配（例如，某个特定问题只在某些条件下才会出现时）
- [`issueMatcher`](https://developer.apple.com/documentation/xctest/xctexpectedfailure/options/3726086-issuematcher) 可以设置为一个闭包，从而只将某些问题标记为已知问题，并允许其他问题被记录为测试失败

测试库包含 `withKnownIssue()` 的若干重载，它们接受具有类似行为的额外参数：

- ``withKnownIssue(_:isIntermittent:sourceLocation:_:when:matching:)``
- ``withKnownIssue(_:isIntermittent:isolation:sourceLocation:_:when:matching:)``

要有条件地启用已知问题匹配，或者只匹配特定类型的问题：

@Row {
  @Column {
    ```swift
    // Before
    func testGrillWorks() async {
      let options = XCTExpectedFailure.Options()
      options.isEnabled = FoodTruck.shared.hasGrill
      options.issueMatcher = { issue in
        issue.type == thrownError
      }
      XCTExpectFailure(
        "Grill is out of fuel",
        options: options
      ) {
        try FoodTruck.shared.grill.start()
      }
      ...
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Test func grillWorks() async {
      withKnownIssue("Grill is out of fuel") {
        try FoodTruck.shared.grill.start()
      } when: {
        FoodTruck.shared.hasGrill
      } matching: { issue in
        issue.error != nil
      }
      ...
    }
    ```
  }
}

借助互操作性，`withKnownIssue()` 也可以匹配 XCTest 的问题：

```swift
@Test func `Mark an XCTest assertion failure as known`() {
  withKnownIssue {
    XCTFail("Interop failure")
  }
}
```

### 按顺序运行测试

默认情况下，测试库会并行运行套件中的所有测试。而 XCTest 的默认行为是按顺序运行套件中的每个测试。如果你的测试使用了全局变量之类的共享状态，那么在并行运行测试时，你可能会看到意外的行为，包括不可靠的测试结果。

使用 ``Trait/serialized`` 标注你的测试套件，即可让该套件中的测试串行运行：

@Row {
  @Column {
    ```swift
    // Before
    class RefrigeratorTests : XCTestCase {
      func testLightComesOn() throws {
        try FoodTruck.shared.refrigerator.openDoor()
        XCTAssertEqual(FoodTruck.shared.refrigerator.lightState, .on)
      }

      func testLightGoesOut() throws {
        try FoodTruck.shared.refrigerator.openDoor()
        try FoodTruck.shared.refrigerator.closeDoor()
        XCTAssertEqual(FoodTruck.shared.refrigerator.lightState, .off)
      }
    }
    ```
  }
  @Column {
    ```swift
    // After
    @Suite(.serialized)
    class RefrigeratorTests {
      @Test func lightComesOn() throws {
        try FoodTruck.shared.refrigerator.openDoor()
        #expect(FoodTruck.shared.refrigerator.lightState == .on)
      }

      @Test func lightGoesOut() throws {
        try FoodTruck.shared.refrigerator.openDoor()
        try FoodTruck.shared.refrigerator.closeDoor()
        #expect(FoodTruck.shared.refrigerator.lightState == .off)
      }
    }
    ```
  }
}

更多信息请参阅 <doc:Parallelization>。

### 附加值

在 XCTest 中，你可以创建 [`XCTAttachment`](https://developer.apple.com/documentation/xctest/xctattachment) 的实例，用来表示任意数据、文件、属性列表、可编码对象、图像，以及在测试失败时能派上用场的其他类型的信息。Swift Testing 提供了一个 ``Attachment`` 类型，用途大致相同。

要将测试中的某个值附加到测试运行的输出中，该值必须遵循 ``Attachable`` 协议。测试库为多种标准库和 Foundation 类型提供了默认的遵循。

如果你想附加其他类型的值，而该类型已经遵循了 [`Encodable`](https://developer.apple.com/documentation/swift/encodable) 或 [`NSSecureCoding`](https://developer.apple.com/documentation/foundation/nssecurecoding)，那么当你导入 Foundation 时，测试库会自动提供默认实现：

@Row {
  @Column {
    ```swift
    // Before
    import Foundation

    class Tortilla: NSSecureCoding { /* ... */ }

    func testTortillaIntegrity() async {
      let tortilla = Tortilla(diameter: .large)
      ...
      let attachment = XCTAttachment(
        archivableObject: tortilla
      )
      self.add(attachment)
    }
    ```
  }
  @Column {
    ```swift
    // After
    import Foundation

    struct Tortilla: Codable, Attachable { /* ... */ }

    @Test func tortillaIntegrity() async {
      let tortilla = Tortilla(diameter: .large)
      ...
      Attachment.record(tortilla)
    }
    ```
  }
}

如果你的某个类型不（或无法）遵循 `Encodable` 或 `NSSecureCoding`，或者你想在将它附加到测试时对其序列化方式进行精细控制，可以自己提供 ``Attachable/withUnsafeBytes(for:_:)`` 的实现。

<!-- NOTE: not discussing attaching to activities here since there is not yet an
equivalent interface in Swift Testing. -->

## See Also

- <doc:DefiningTests>
- <doc:OrganizingTests>
- <doc:Expectations>
- <doc:known-issues>

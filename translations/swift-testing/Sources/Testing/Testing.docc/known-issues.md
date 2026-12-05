# 已知问题

<!--
This source file is part of the Swift.org open source project

Copyright © 2023–2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

在运行测试时将问题标记为已知问题。

## 概述

测试库提供了若干名为 `withKnownIssue()` 的函数，你可以用它们将问题标记为已知问题。使用它们可以告诉测试库：如果只记录了已知问题，就不应将测试标记为失败。

### 将预期失败标记为已知问题

请看一个只包含单个预期的测试函数：

```swift
@Test func grillHeating() throws {
  var foodTruck = FoodTruck()
  try foodTruck.startGrill()
  #expect(foodTruck.grill.isHeating) // ❌ Expectation failed
}
```

如果 `isHeating` 属性的值为 `false`，`#expect` 就会记录一个问题。如果你无法修复根本问题，可以将失败的代码包裹在传给 `withKnownIssue()` 的闭包中：

```swift
@Test func grillHeating() throws {
  var foodTruck = FoodTruck()
  try foodTruck.startGrill()
  withKnownIssue("Propane tank is empty") {
    #expect(foodTruck.grill.isHeating) // Known issue
  }
}
```

这样，`#expect` 记录的问题就会被视为「已知」问题，测试也不会被标记为失败。你可以附上一条可选的注释，来解释问题或提供上下文。

### 将抛出的错误标记为已知问题

如果传给 `withKnownIssue()` 的闭包捕获到一个 `Error`，代表该错误的问题就会被标记为已知问题。继续前面的示例，假设问题出在 `startGrill()` 函数抛出了错误。你同样可以在这种情况下使用 `withKnownIssue()`：

```swift
@Test func grillHeating() {
  var foodTruck = FoodTruck()
  withKnownIssue {
    try foodTruck.startGrill() // Known issue
    #expect(foodTruck.grill.isHeating)
  }
}
```

由于从闭包中抛出的所有错误都会被捕获并解释为已知问题，`withKnownIssue()` 函数本身不会抛出错误。因此，任何依赖于该抛出调用成功执行的后续代码（例如 `startGrill()` 之后的 `#expect`）都必须包含在闭包中，以避免产生额外的问题。

- Note: 对于任何被视为已知问题的错误，推荐使用 `withKnownIssue()` 而不是 `#expect(throws:)`，这样测试状态和结果能更准确地反映实际情况。

### 匹配特定的问题

默认情况下，`withKnownIssue()` 会将调用主体闭包期间记录的所有问题都视为已知问题。如果可能记录多个问题，你可以传入一个标签为 `matching:` 的尾随闭包，它会针对每个记录的问题调用一次，以判断该问题是否应被视为已知问题：

```swift
@Test func batteryLevel() throws {
  var foodTruck = FoodTruck()
  try withKnownIssue {
    let batteryLevel = try #require(foodTruck.batteryLevel) // Known
    #expect(batteryLevel >= 0.8) // Not considered known
  } matching: { issue in
    guard case .expectationFailed(let expectation) = issue.kind else {
      return false
    }
    return expectation.isRequired
  }
}
```

### 解决已知问题

如果在调用 `function` 期间没有记录任何问题，`withKnownIssue()` 会另外记录一个问题，指出没有记录到任何问题。这会提醒你根本问题可能已经解决，以便你进行调查，并在不再需要时考虑移除 `withKnownIssue()`。

### 处理不确定性失败

如果 `withKnownIssue()` 有时成功，有时却记录一个表明没有已知问题的问题，这可能意味着存在不确定性失败，或者这是一个「不稳定」的测试。

解决不确定性测试失败的第一步，是分析被测试的代码并确定不可预测行为的来源。如果你发现了竞态条件之类的 bug，理想的解决办法是修复根本问题，让代码的行为始终保持一致，即使它仍然会表现出该已知问题。

如果根本问题只在某些情况下出现，可以考虑加入一个前置条件。例如，如果烤架只在没有丙烷时才无法加热，你可以传入一个标签为 `when:` 的尾随闭包，由它决定主体闭包中记录的问题是否应被视为已知问题：

```swift
@Test func grillHeating() throws {
  var foodTruck = FoodTruck()
  try foodTruck.startGrill()
  withKnownIssue {
    // Only considered known when hasPropane == false
    #expect(foodTruck.grill.isHeating)
  } when: {
    !hasPropane
  }
}
```

如果根本问题不可预测、会随机失败，你可以传入 `isIntermittent: true`，让测试库知道它并不总会出现。这样，当记录到的已知问题数为零时，测试库就不会记录问题：

```swift
@Test func grillHeating() throws {
  var foodTruck = FoodTruck()
  try foodTruck.startGrill()
  withKnownIssue(isIntermittent: true) {
    #expect(foodTruck.grill.isHeating)
  }
}
```

## Topics

### 在测试中记录已知问题

- ``withKnownIssue(_:isIntermittent:sourceLocation:_:)``
- ``withKnownIssue(_:isIntermittent:isolation:sourceLocation:_:)``
- ``withKnownIssue(_:isIntermittent:sourceLocation:_:when:matching:)``
- ``withKnownIssue(_:isIntermittent:isolation:sourceLocation:_:when:matching:)``
- ``KnownIssueMatcher``

### 描述失败或警告

- ``Issue``

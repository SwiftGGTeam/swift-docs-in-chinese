# 退出测试

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023–2025 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

@Metadata {
  @Available(Swift, introduced: 6.2)
  @Available(Xcode, introduced: 26.0)
}

使用退出测试来测试可能导致测试进程退出的功能。

## 概述

你的代码中可能包含对 [`precondition()`](https://developer.apple.com/documentation/swift/precondition(_:_:file:line:))、[`fatalError()`](https://developer.apple.com/documentation/swift/fatalerror(_:file:line:)) 或其他可能导致当前进程退出的函数的调用。例如：

```swift
extension Customer {
  func eat(_ food: consuming some Food) {
    precondition(food.isDelicious, "Tasty food only!")
    precondition(food.isNutritious, "Healthy food only!")
    ...
  }
}
```

在这个函数中，如果 `food.isDelicious` 或 `food.isNutritious` 为 `false`，前置条件就会失败，Swift 会强制进程退出。你可以编写退出测试来验证上面这样的前置条件，并确保你的函数能正确捕获无效输入。

- Note: 退出测试可在 macOS、Linux、FreeBSD、OpenBSD 和 Windows 上使用。

### 创建退出测试

要创建退出测试，请调用 ``expect(processExitsWith:observing:_:sourceLocation:performing:)`` 或 ``require(processExitsWith:observing:_:sourceLocation:performing:)`` 宏：

```swift
@Test func `Customer won't eat food unless it's delicious`() async {
  let result = await #expect(processExitsWith: .failure) {
    var food = ...
    food.isDelicious = false
    Customer.current.eat(food)
  }
}
```

你传给该宏的闭包或函数引用就是退出测试的*主体*。在运行时执行退出测试时，测试库会使用与当前进程相同的可执行文件启动一个新进程。随后，当前任务会被挂起（就像使用 `await` 时那样），等待子进程退出。

- Note: 一个退出测试不能在另一个退出测试中运行。

父进程不会调用退出测试的主体。相反，子进程会把退出测试的主体当作它的 `main()` 函数并直接调用它。

<!-- TODO: discuss @MainActor isolation or lack thereof -->

如果主体在子进程退出之前返回，进程就会像 `main()` 正常返回那样退出。如果主体抛出错误，Swift 会像处理从 `main()` 抛出的错误那样处理它，并强制进程异常退出。

### 指定退出条件

创建退出测试时，请传入一个 ``ExitTest/Condition`` 实例，来指定你预期子进程以何种方式退出：

- 如果你预期退出测试的主体会运行完毕或正常退出（例如，调用 C 标准库中的 [`exit(EXIT_SUCCESS)`](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/exit.3.html)），请传入 ``ExitTest/Condition/success``。
- 如果你预期主体会导致子进程异常退出，但系统报告的确切状态并不重要，请传入 ``ExitTest/Condition/failure``。
- 如果你需要检查特定的退出码或信号，请传入 ``ExitTest/Condition/exitCode(_:)`` 或 ``ExitTest/Condition/signal(_:)``。

子进程退出后，父进程会恢复运行，并将子进程的退出状态与你传入的预期退出条件进行比较。如果两者匹配，退出测试就通过；否则测试失败，测试库会记录一个问题。

### 从父进程捕获状态

要将信息从父进程传递给子进程，请在退出测试主体的[捕获列表](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/closures/#值捕获)中指定你要传递的 Swift 值：

```swift
@Test(arguments: Food.allJunkFood)
func `Customer won't eat food unless it's nutritious`(_ food: Food) async {
  await #expect(processExitsWith: .failure) { [food] in
    Customer.current.eat(food)
  }
}
```

- Note: 如果你在低于 6.3 版本的 Swift 编译器中使用 ``expect(processExitsWith:observing:_:sourceLocation:performing:)`` 或 ``require(processExitsWith:observing:_:sourceLocation:performing:)``，该宏不会捕获状态。

如果被捕获的值是当前函数的参数或者是 `self`，编译器会推断该值的类型。否则，请使用 `as` 运算符显式指定该值的类型：

```swift
@Test func `Customer won't eat food unless it's nutritious`() async {
  var food = ...
  food.isNutritious = false
  await #expect(processExitsWith: .failure) { [self, food = food as Food] in
    self.prepare(food)
    Customer.current.eat(food)
  }
}
```

你在退出测试中捕获的每个值都必须遵循 [`Sendable`](https://developer.apple.com/documentation/swift/sendable) 和 [`Codable`](https://developer.apple.com/documentation/swift/codable)。测试库通过执行以下步骤，将每个值传递给退出测试主体：

1. 在父进程中使用 [`encode(to:)`](https://developer.apple.com/documentation/swift/encodable/encode(to:)) 对每个值进行编码
2. 将编码后的值传递给子进程
3. 在子进程中使用 [`init(from:)`](https://developer.apple.com/documentation/swift/decodable/init(from:)) 对每个值进行解码

如果某个被捕获值的类型没有同时遵循 `Sendable` 和 `Codable`，或者该值没有在退出测试主体的捕获列表中显式指定，编译器就会报错：

```swift
@Test func `Customer won't eat food unless it's nutritious`() async {
  var food = ...
  food.isNutritious = false
  await #expect(processExitsWith: .failure) {
    Customer.current.eat(food) // ❌ ERROR: implicitly capturing 'food'
  }
}
```

### 收集子进程的输出

``expect(processExitsWith:observing:_:sourceLocation:performing:)`` 和 ``require(processExitsWith:observing:_:sourceLocation:performing:)`` 宏会返回一个 ``ExitTest/Result`` 实例，其中包含有关子进程状态的信息。

默认情况下，子进程在配置时没有标准输出流或标准错误流。如果你的测试需要检查这两个流中任一个的内容，请将对应 ``ExitTest/Result`` 属性的键路径传给该宏：

```swift
extension Customer {
  func eat(_ food: consuming some Food) {
    print("Let's see if I want to eat \(food)...")
    precondition(food.isDelicious, "Tasty food only!")
    precondition(food.isNutritious, "Healthy food only!")
    ...
  }
}

@Test func `Customer won't eat food unless it's delicious`() async {
  let result = await #expect(
    processExitsWith: .failure,
    observing: [\.standardOutputContent]
  ) {
    var food = ...
    food.isDelicious = false
    Customer.current.eat(food)
  }
  if let result {
    #expect(result.standardOutputContent.contains(UInt8(ascii: "L")))
  }
}
```

- Note: 标准输出流和标准错误流的内容可以包含任意字节序列，包括不是有效 UTF-8、无法用 [`String.init(cString:)`](https://developer.apple.com/documentation/swift/string/init(cstring:)-6kr8s) 解码的序列。这些流在子进程中可全局访问，在退出测试中运行的任何代码都可能向其写入内容，包括操作系统以及你在包描述或 Xcode 项目中声明的任何第三方依赖。

即使你没有观察 `\.exitStatus`，测试库也总会将 ``ExitTest/Result/exitStatus`` 设置为子进程的实际退出状态（由系统报告）。

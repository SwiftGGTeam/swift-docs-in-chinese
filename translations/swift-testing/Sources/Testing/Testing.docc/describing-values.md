# 描述和反射值

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024–2026 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

为测试中使用的值添加自定义描述和镜像。

## 概述

测试库提供了 ``CustomTestStringConvertible`` 和 ``CustomTestReflectable`` 两个协议，你可以用它们来自定义 Swift 中值的呈现方式。测试库使用这些协议来描述参数化测试的参数；当对 ``expect(_:_:sourceLocation:)`` 或 ``require(_:_:sourceLocation:)-5l63q`` 的调用失败时，也使用它们来描述你传给这些宏的值。

## 自定义值的描述

当你只想*在测试期间*自定义某个值的描述时，可以使用 ``CustomTestStringConvertible`` 协议。当测试库将某个值作为测试输出的一部分呈现时，如果该值的类型遵循这个协议，就会用它来描述自身。例如，这个协议会影响你作为参数传给测试函数的值的显示，以及作为预期失败组成部分的值的显示。

默认情况下，测试库使用 [`String(describing:)`](https://developer.apple.com/documentation/swift/string/init(describing:)-67ncf) 将值转换为字符串。对于某些类型及其值，这样得到的字符串可能并不合适。如果你让值的类型遵循 ``CustomTestStringConvertible``，测试库就会改用其 ``CustomTestStringConvertible/testDescription`` 属性的值。

例如，请看下面的类型：

```swift
enum Food: CaseIterable {
  case paella, oden, ragu
}
```

如果你把这个枚举的成员组成的数组传给一个参数化测试函数：

```swift
@Test(arguments: Food.allCases)
func isDelicious(_ food: Food) { ... }
```

那么测试库需要在输出中呈现数组中的所有元素，但这些值的默认描述可能不够有表现力：

```
◇ Test case passing 1 argument food → .paella to isDelicious(_:) started.
◇ Test case passing 1 argument food → .oden to isDelicious(_:) started.
◇ Test case passing 1 argument food → .ragu to isDelicious(_:) started.
```

采用 ``CustomTestStringConvertible`` 后，你就可以在测试输出中改用自定义的描述。

```swift
extension Food: CustomTestStringConvertible {
  var testDescription: String {
    switch self {
    case .paella:
      "paella valenciana"
    case .oden:
      "おでん"
    case .ragu:
      "ragù alla bolognese"
    }
  }
}
```

随后，测试库会使用 ``CustomTestStringConvertible/testDescription`` 来呈现这些值：

```
◇ Test case passing 1 argument food → paella valenciana to isDelicious(_:) started.
◇ Test case passing 1 argument food → おでん to isDelicious(_:) started.
◇ Test case passing 1 argument food → ragù alla bolognese to isDelicious(_:) started.
```

## 自定义值的反射

当对 ``expect(_:_:sourceLocation:)`` 或 ``require(_:_:sourceLocation:)-5l63q`` 的调用失败时，测试库会在输出中呈现你传给这些宏的一个或多个值。

如果这些值包含你可能感兴趣的属性，测试库会使用 [`Mirror.init(reflecting:)`](https://developer.apple.com/documentation/swift/mirror/init(reflecting:)) 对它们进行拆解。例如，如果 `isDelicious(_:)` 测试失败，你可能会看到如下输出：

```
✘ Test isDelicious(_:) recorded an issue with 1 argument food → sandwich
↳ food.isDelicious → false
↳   food → sandwich
↳     sandwich → (toppings: [Food.pickles, Food.candyCorn])
↳       toppings → [Food.pickles, Food.candyCorn]
↳   isDelicious → false
```

这样的输出很有表现力，但也包含冗余信息。你可以让 `Food` 遵循 ``CustomTestReflectable`` 协议，来进一步精简输出。

```swift
extension Food: CustomTestReflectable {
  var customTestMirror: Mirror {
    switch self {
    case let .sandwich(toppings):
      let ingredientNames = toppings.map { String(describingForTest: $0) }
      return Mirror(
        self,
        children: [(label: "toppings", value: ingredientNames)]
      )
    default:
      Mirror(self, children: [])
    }
  }
}
```

有了这个遵循之后，失败测试的输出会变成：

```
✘ Test isDelicious(_:) recorded an issue with 1 argument food → sandwich
↳ food.isDelicious → false
↳   food → sandwich
↳     toppings → ["pickles", "candy corn"]
↳   isDelicious → false
```

## 使用私有属性实现自定义描述

如果你的类型的部分或全部状态是 `private` 的，或者因其他原因对测试 target 不可见，你可能无法在测试 target 中实现 ``CustomTestStringConvertible/testDescription`` 或 ``CustomTestReflectable/customTestMirror``。你可以在生产 target 中实现这些属性，而不添加对任一协议的遵循，然后在测试 target 中添加空的协议遵循。请确保这些属性使用 `internal` 或 `package` 可见性，以便测试 target 能够使用它们。

```swift
// In your production target:

extension Food {
  package var testDescription: String { ... }
  package var customTestMirror: Mirror { ... }
}
  
// In your test target:

import FoodTruck

extension Food: CustomTestStringConvertible, CustomTestReflectable {}
```

- Note: 如果这些属性使用 `internal` 可见性，你必须在测试 target 中使用 `@testable` 特性导入生产 target。

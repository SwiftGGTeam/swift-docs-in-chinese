# 使用测试套件类型组织测试函数

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023-2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

将测试组织到测试套件中。

## 概述

当测试函数数量很多时，将它们组织到测试套件中会很有帮助。

可以通过以下两种方式之一把测试函数添加到测试套件中：

@Comment{ * 将它与其他测试函数放在同一个文件中。 }
* 将它放在一个 Swift 类型中。
* 将它放在一个 Swift 类型中，并用 `@Suite` 特性标注该类型。

测试库并不需要 `@Suite` 特性就能识别出某个类型包含测试函数，但添加它之后，你就可以自定义测试套件在 IDE 和命令行中的显示方式。如果将 ``Trait/tags(_:)`` 或 ``Trait/disabled(_:sourceLocation:)`` 之类的 trait 应用到测试套件上，套件中包含的测试会自动继承它。

除了测试函数以及 Swift 类型可以包含的其他任何成员之外，测试套件类型还可以在其内部嵌套其他测试套件。要添加嵌套的测试套件类型，只需在外层测试套件类型的作用域内再声明一个类型即可。

默认情况下，套件中包含的测试彼此并行运行。关于测试并行化的更多信息，请参阅 <doc:Parallelization>。

### 自定义套件的名称

要自定义测试套件的名称，请将一个字符串字面量作为参数传给 `@Suite` 特性：

```swift
@Suite("Food truck tests") struct FoodTruckTests {
  @Test func foodTruckExists() { ... }
}
```

要进一步自定义测试函数的外观和行为，请使用 ``Trait/tags(_:)`` 之类的 [trait](doc:Traits)。

## 测试套件类型中的测试函数

如果某个类型包含声明为实例方法（即既没有 `static` 关键字也没有 `class` 关键字）的测试函数，测试库会在运行时先初始化该类型的一个实例，再在这个实例上调用该测试函数。如果某个测试套件类型包含多个声明为实例方法的测试函数，那么每个测试函数都会在该类型的不同实例上调用。因此，下面的测试套件和测试函数：

```swift
@Suite struct FoodTruckTests {
  @Test func foodTruckExists() { ... }
}
```

等价于：

```swift
@Suite struct FoodTruckTests {
  func foodTruckExists() { ... }

  @Test static func staticFoodTruckExists() {
    let instance = FoodTruckTests()
    instance.foodTruckExists()
  }
}
```

### 测试套件类型的约束

当一个类型被用作测试套件时，它会受到一些普通 Swift 类型不受的约束。

#### 可能需要构造器

如果某个类型包含声明为实例方法的测试函数，那么必须能够使用一个无参数的构造器来初始化该类型的实例。这个构造器可以是以下各项的任意组合：

- 隐式或显式
- 同步或异步
- 抛出或不抛出
- `private`、`fileprivate`、`internal`、`package` 或 `public`

例如：

```swift
@Suite struct FoodTruckTests {
  var batteryLevel = 100

  @Test func foodTruckExists() { ... } // ✅ OK: The type has an implicit init().
}

@Suite struct CashRegisterTests {
  private init(cashOnHand: Decimal = 0.0) async throws { ... }

  @Test func calculateSalesTax() { ... } // ✅ OK: The type has a callable init().
}

struct MenuTests {
  var foods: [Food]
  var prices: [Food: Decimal]

  @Test static func specialOfTheDay() { ... } // ✅ OK: The function is static.
  @Test func orderAllFoods() { ... } // ❌ ERROR: The suite type requires init().
}
```

当测试套件不满足这一要求时，编译器会报错。

#### 测试套件类型必须始终可用

虽然可以将 `@available` 应用到测试函数上，以限制其在运行时的可用性，但测试套件类型（以及包含它的任何类型）*不得*使用 `@available` 特性进行标注：

```swift
@Suite struct FoodTruckTests { ... } // ✅ OK: The type is always available.

@available(macOS 11.0, *) // ❌ ERROR: The suite type must always be available.
@Suite struct CashRegisterTests { ... }

@available(macOS 11.0, *) struct MenuItemTests { // ❌ ERROR: The suite type's
                                                 // containing type must always
                                                 // be available too.
  @Suite struct BurgerTests { ... }
}
```

当测试套件不满足这一要求时，编译器会报错。

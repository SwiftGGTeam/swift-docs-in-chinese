# 实现参数化测试

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023-2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

指定不同的输入参数，从一个测试函数生成多个测试用例。

## 概述

有些测试需要针对许多不同的输入运行。例如，一个测试可能需要验证某个枚举的所有成员。测试库允许开发者指定一个或多个在测试期间进行迭代的集合，这些集合中的元素会被传给测试函数。使用一组特定参数值对测试函数进行的一次调用，称为一个测试*用例*。

默认情况下，一个测试函数的各个测试用例彼此并行运行。关于测试并行化的更多信息，请参阅 <doc:Parallelization>。

### 对一个值数组进行参数化

一种很常见的需求是：针对一个包含待测试值的数组，将某个测试运行 *n* 次。请看下面的测试函数：

```swift
enum Food {
  case burger, iceCream, burrito, noodleBowl, kebab
}

@Test("All foods available")
func foodsAvailable() async throws {
  for food: Food in [.burger, .iceCream, .burrito, .noodleBowl, .kebab] {
    let foodTruck = FoodTruck(selling: food)
    #expect(await foodTruck.cook(food))
  }
}
```

如果这个测试函数对数组中的某个值失败了，可能很难看出是哪个值失败了。为此，可以让这个测试函数*针对*各种输入*进行参数化*：

```swift
enum Food {
  case burger, iceCream, burrito, noodleBowl, kebab
}

@Test("All foods available", arguments: [Food.burger, .iceCream, .burrito, .noodleBowl, .kebab])
func foodAvailable(_ food: Food) async throws {
  let foodTruck = FoodTruck(selling: food)
  #expect(await foodTruck.cook(food))
}
```

当把一个集合传给 `@Test` 特性来进行参数化时，测试库会把集合中的每个元素依次作为第一个（也是唯一一个）参数传给测试函数。这样，如果测试对一个或多个输入失败，相应的诊断信息就能清楚地指出需要检查哪些输入。

### 对枚举的成员进行参数化

上一个示例包含一个硬编码的待测试 `Food` 成员列表。如果 `Food` 是一个遵循 `CaseIterable` 的枚举，你可以改为这样写：

```swift
enum Food: CaseIterable {
  case burger, iceCream, burrito, noodleBowl, kebab
}

@Test("All foods available", arguments: Food.allCases)
func foodAvailable(_ food: Food) async throws {
  let foodTruck = FoodTruck(selling: food)
  #expect(await foodTruck.cook(food))
}
```

这样一来，如果向 `Food` 枚举添加了新的成员，这个函数就会自动对它进行测试。

### 对整数区间进行参数化

可以针对一个整数闭区间对测试函数进行参数化：

```swift
@Test("Can make large orders", arguments: 1 ... 100)
func makeLargeOrder(count: Int) async throws {
  let foodTruck = FoodTruck(selling: .burger)
  #expect(await foodTruck.cook(.burger, quantity: count))
}
```

- Note: 非常大的区间（例如 `0 ..< .max`）可能需要极长的时间来测试，或者可能因资源限制而永远无法完成。

### 将相同的参数传给多个测试函数

如果你想把同一个参数集合传给两个或更多参数化测试函数，可以将这些参数提取到一个单独的函数或属性中，然后将其传给每个 `@Test` 特性。例如：

```swift
extension Food {
  static var bestSelling: [Food] {
    get async throws { /* ... */ }
  }
}

@Test(arguments: try await Food.bestSelling)
func `Order entree`(food: Food) {
  let foodTruck = FoodTruck()
  #expect(foodTruck.order(food))
}

@Test(arguments: try await Food.bestSelling)
func `Package leftovers`(food: Food) throws {
  let foodTruck = FoodTruck()
  let container = try #require(foodTruck.container(fitting: food))
  try container.add(food)
}
```

> Tip: 你可以在传给 `arguments:` 的表达式前加上 `try` 或 `await`。测试库只有在确定相关测试将会运行时，才会惰性地对它们求值。

### 使用多个集合进行测试

可以使用多个集合进行测试。请看下面的测试函数：

```swift
@Test("Can make large orders", arguments: Food.allCases, 1 ... 100)
func makeLargeOrder(of food: Food, count: Int) async throws {
  let foodTruck = FoodTruck(selling: food)
  #expect(await foodTruck.cook(food, quantity: count))
}
```

第一个集合中的元素作为第一个参数传给测试函数，第二个集合中的元素作为第二个参数传入。

假设 `Food` 枚举中有五个成员，那么这个测试函数在运行时会以食物与订单数量的每一种可能组合被调用 500 次（5 x 100）。这些组合称为这些集合的笛卡尔积。

要避免上面所示的组合语义，请使用 [`zip()`](https://developer.apple.com/documentation/swift/zip(_:_:))：

```swift
@Test("Can make large orders", arguments: zip(Food.allCases, 1 ... 100))
func makeLargeOrder(of food: Food, count: Int) async throws {
  let foodTruck = FoodTruck(selling: food)
  #expect(await foodTruck.cook(food, quantity: count))
}
```

经过 zip 的序列会被自动「解构」为两个参数，然后传给测试函数进行求值。

修改后的测试函数会针对 zip 序列中的每个元组调用一次，总共调用五次，而不是 500 次。换句话说，传给这个测试函数的输入是 `(.burger, 1)`、`(.iceCream, 2)`、……、`(.kebab, 5)`，而不是 `(.burger, 1)`、`(.burger, 2)`、`(.burger, 3)`、……、`(.kebab, 99)`、`(.kebab, 100)`。

### 运行选定的测试用例

如果参数化测试满足某些要求，测试库就允许人们运行它所包含的特定测试用例。当一个测试有许多用例但只有部分用例失败时，这会很有用，因为它让你能够单独地重新运行和调试那些失败的用例。

要支持运行选定的测试用例，必须能够确定性地匹配测试用例的参数。当有人尝试运行某个参数化测试函数中选定的测试用例时，测试库会逐一检查这些测试用例的每个参数是否遵循若干已知协议之一；如果某个测试用例的所有参数都遵循其中某个协议，就可以选择性地运行该测试用例。下面按优先级顺序（从高到低）列出了这些已知协议：

1. ``CustomTestArgumentEncodable``
1. `RawRepresentable`，其中 `RawValue` 遵循 `Encodable`
1. `Encodable`
1. `Identifiable`，其中 `ID` 遵循 `Encodable`

如果某个测试用例的任何参数不满足上述要求之一，那么整个测试用例就无法被选择性地运行。

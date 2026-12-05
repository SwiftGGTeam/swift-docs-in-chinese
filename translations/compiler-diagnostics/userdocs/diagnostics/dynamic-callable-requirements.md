# @dynamicCallable 的实现要求（DynamicCallable）

## 概述

如果一个类型被标记了 `@dynamicCallable` 特性，它就必须提供 `dynamicallyCall(withArguments:)`、`dynamicallyCall(withKeywordArguments:)` 或两者的有效实现。如果没有做到这一点，编译时就会报错。注意，要支持带关键字实参的调用，就必须实现 `dynamicallyCall(withKeywordArguments:)`。

`dynamicallyCall(withArguments:)` 的实现要被视为有效，必须满足：
- 是一个实例方法。不允许使用 `static` 或 `class` 实现。
- 其实参类型遵循 `ExpressibleByArrayLiteral` 协议。这通常是内置的 `Array` 类型。
- `dynamicallyCall(withArguments:)` 的返回类型可以是任何有效类型。

`dynamicallyCall(withKeywordArguments:)` 的实现要被视为有效，必须满足：
- 是一个实例方法。不允许使用 `static` 或 `class` 实现。
- 其实参类型遵循 `ExpressibleByDictionaryLiteral` 协议。它可以是 `Dictionary`、`KeyValuePairs`（可用于支持重复的关键字实参），或其他遵循该协议的类型。
- 实参类型的 `Key` 关联类型必须遵循 `ExpressibleByStringLiteral` 协议。这个类型用于表示动态实参的关键字。
- 实参类型的 `Value` 关联类型以及 `dynamicallyCall(withKeywordArguments:)` 的返回类型可以是任何有效类型。

## See also

- [SE-0216](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0216-dynamic-callable.md)

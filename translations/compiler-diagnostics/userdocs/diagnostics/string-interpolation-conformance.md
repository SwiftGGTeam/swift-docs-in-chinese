# 遵循 `StringInterpolationProtocol`（StringInterpolationConformance）

## 概述

遵循 `ExpressibleByStringInterpolation` 的类型会使用一个名为 `StringInterpolation` 的辅助类型来执行插值。许多类型可以使用 `DefaultStringInterpolation`，它实现了 `String` 的插值行为。类型也可以通过提供自己的、遵循 `StringInterpolationProtocol` 的类型来实现自定义行为。

除了正式要求 `init(literalCapacity:interpolationCount:)` 和 `appendLiteral(_:)` 之外，`StringInterpolationProtocol` 还有一个额外的非正式要求：`appendInterpolation`。使用 `\()` 语法的字符串插值会被转换为对匹配的 `appendInterpolation` 方法的调用。

遵循 `StringInterpolationProtocol` 的类型必须至少提供一个满足以下条件的 `appendInterpolation` 方法：

- 是实例方法，而不是 `static` 或 `class` 方法
- 没有指定返回类型、显式返回 `Void`，或者标记了 `@discardableResult` 特性
- 其访问级别至少与包含它的类型一样高

`appendInterpolation` 方法的参数列表、泛型参数、可用性以及抛出错误的行为都没有任何限制。

如果 `appendInterpolation` 被重载，Swift 编译器会根据每个插值的标签和参数类型选择合适的重载。在选择重载时，任何可访问的 `appendInterpolation` 实例方法都可能被使用，即使它不满足上述所有要求。但是，如果一个遵循 `StringInterpolationProtocol` 的类型没有任何满足所有要求的 `appendInterpolation` 方法，就会在编译时报告错误。

要进一步了解如何自定义字符串插值行为，请参阅标准库中 `ExpressibleByStringInterpolation` 和 `StringInterpolationProtocol` 协议的文档。

# 名义类型（NominalTypes）

## 概述

在 Swift 中，如果一个类型在代码中的某处由声明显式命名，它就被视为名义类型。名义类型的例子包括类、结构体和枚举。名义类型是 Swift 中的一个重要概念，因为它们可以遵循协议、可以被扩展，并且可以使用构造器语法 `MyType()` 创建值。

相比之下，非名义类型不具备这些能力。许多非名义类型是通过组合其他类型得到的。例子包括像 `(Int) -> (String)` 这样的函数类型、像 `(Int, String)` 这样的元组类型、像 `Int.Type` 这样的元类型，以及 `Any` 和 `AnyObject` 这样的特殊类型。

由于协议是由代码中的声明命名的，它可以遵循（换句话说，细化）其他协议，也可以被扩展。然而，当协议名被写作常量或变量的类型时，例如 `let value: MyProtocol`，这个名称指代的是一个独立的、非名义的存在类型，它为任何遵循该协议的具体类型的值提供一个“盒子”。存在类型本身不遵循任何协议，不能被扩展，也不能使用构造器语法 `MyProtocol()` 创建值。

关于使用存在类型的更多信息，请参阅《Swift 编程语言》中的[协议作为类型][protocols-as-types]。

## See Also

- [协议作为类型][protocols-as-types]

[protocols-as-types]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/protocols/#协议作为类型

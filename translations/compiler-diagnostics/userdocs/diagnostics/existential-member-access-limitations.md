# 使用引用了 `Self` 或以 `Self` 为根的关联类型的协议成员（ExistentialMemberAccess）

协议要求和协议扩展成员可以通过泛型参数上的遵循约束、不透明结果类型，或者协议类型本身来访问：

## 概述

```swift
// An appropriately constrained generic parameter.
func foo<T: CustomStringConvertible>(arg: T) {
  let description: String = arg.description
}

do {
  // An appropriately constrained opaque result type.
  func foo() -> some CustomStringConvertible { true }

  let description: String = foo().description
}

// The protocol type.
func foo(arg: CustomStringConvertible) {
  let description: String = arg.description
}
```

前两种方式可以完全访问协议接口，但当协议被用作类型而非约束时，并非所有成员都可以访问。具体来说，如果某个协议成员的类型签名中引用了 `Self` 或以 `Self` 为根的关联类型，就不能在协议类型上访问这个成员。之所以不支持在协议类型上访问这类成员，是因为目前对于协议类型 `P` 而言，编译器还没有为 `Self` 以及以 `Self` 为根的关联类型确定明确的含义和表示方式。因此，下面的代码是不允许的：

```swift
protocol Shape {
  func matches(_ other: Self) -> Bool
}

func foo(_ shape: Shape) {
  // error: member 'matches' cannot be used on value of protocol type 'Shape'; use a generic constraint instead
  shape.matches(shape)
}

func foo(_ arg: Identifiable) {
  // error: member 'id' cannot be used on value of protocol type 'Identifiable'; use a generic constraint instead
  _ = arg.id
}
```

这一限制的一个例外是：只在[协变](https://en.wikipedia.org/wiki/Covariance_and_contravariance_(computer_science))位置（例如方法的结果类型）包含 `Self` 的成员。在这种情况下，`Self` 可以被安全地替换为用来访问该成员的协议或协议组合类型，即一个可表示的父类型。另一方面，在逆变的参数类型位置使用这一手法（比如允许将一个类型擦除后的值传给接受 `Self` 的方法）不是类型安全的，会让人有机会传入类型不匹配的实参。

```swift
protocol Shape {
  func duplicate() -> Self
}

func duplicateShape(_ shape: Shape) -> Shape {
  return shape.duplicate // OK, produces a value of type 'Shape'
}
```

大多数涉及使用受上述限制的协议成员的用例，都可以改用受约束的泛型、不透明结果类型或手动编写的类型擦除包装器来支持。要了解更多信息，请参阅语言指南中关于[协议][protocols]、[泛型][generics]和[不透明类型][opaque-types]的章节。为了更好地理解存在类型，并深入探索这些内置抽象模型之间的关系，我们建议阅读[关于改进泛型模型 UI 的设计文档][improving-generics-ui]。

## See Also

- [泛型][generics]
- [改进泛型的 UI][improving-generics-ui]
- [不透明类型][opaque-types]
- [协议][protocols]

[generics]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/generics/
[improving-generics-ui]: https://forums.swift.org/t/improving-the-ui-of-generics/22814
[opaque-types]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/opaquetypes/
[protocols]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/protocols/

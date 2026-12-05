# 多重继承（MultipleInheritance）

## 概述

在某些编程语言中，一个类可以继承多个基类的接口。这一特性称为多重继承，它会显著增加语言的复杂性，Swift 不支持这一特性。作为替代，Swift 允许使用协议来组合接口。

考虑下面的例子：

```swift
protocol Utensil {
    var name: String { get }
}

protocol ServingUtensil: Utensil {
    func serve()
}

extension ServingUtensil {
    func serve() { /* Default implementation. */ }
}

protocol Fork: Utensil {
    func spear()
}

protocol Spoon: Utensil {
    func scoop()
}

struct CarvingFork: ServingUtensil, Fork { /* ... */ }
struct Spork: Spoon, Fork { /* ... */ }
struct Ladle: ServingUtensil, Spoon { /* ... */ }
```

Swift 协议可以声明每个遵循类型都必须实现的接口（类似于 C# 或 Java 等其他编程语言中的抽象类成员），还可以在协议扩展中为这些要求提供可重写的默认实现。

当类继承与协议遵循一起使用时，子类会从基类继承协议遵循，这会带来额外的复杂性。例如，如果遵循协议的基类没有重写某个协议要求的默认实现，那么任何子类也都无法重写它（[#42725]）。

要进一步了解如何定义和采纳协议，请参阅《Swift 编程语言》中的[协议][protocols]一节。要进一步了解类继承，请参阅《Swift 编程语言》中的[继承][inheritance]一节。

## See Also

- [GitHub issue #42725][#42725]
- [继承][inheritance]
- [协议][protocols]

[#42725]: https://github.com/apple/swift/issues/42725
[inheritance]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/inheritance/
[protocols]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/protocols/

# 已弃用的仅实现导入（ImplementationOnlyDeprecated）

用于识别带有 `@_implementationOnly` 特性的 `import` 声明的警告。


## 概述

当应用于 `import` 声明时，编译器内部特性 `@_implementationOnly` 会试图阻止被导入模块中的声明暴露在依赖它的模块的 ABI 或公开接口中。在 [SE-0409] 引入了 `import` 声明上的访问级别支持之后，这个特性就被弃用了。

`@_implementationOnly import` 被弃用的原因之一是：在*没有*启用[库演进][library-evolution]的情况下构建的模块中使用它是不安全的。例如，假设以下代码是一个名为 `Foo` 的库的一部分：

```swift
// Library `Foo`
@_implementationOnly import ImplementationDetail

public struct Bar {
  internal var x: Baz // defined in ImplementationDetail
}
```

如果 `Foo` 没有启用库演进进行编译，那么 `Foo` 的客户端在编译时就必须知道 `Bar` 值的内存布局。然而，对 `ImplementationDetail` 的 `@_implementationOnly import` 使客户端无法查找 `Baz`，而这个类型会影响 `Foo` 的布局。结果，`Foo` 的布局会被错误地计算，从而导致未定义行为。

## See Also

- [SE-0409：导入的访问级别][SE-0409]
- [库演进][library-evolution]

[SE-0409]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0409-access-level-on-imports.md
[library-evolution]: https://swift.swiftgg.team/blog/library-evolution/

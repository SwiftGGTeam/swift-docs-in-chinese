# 存在类型 any（ExistentialAny）

`any` 存在类型语法。


## 概述

`any` 是在 Swift 5.6 中引入的，用来显式地标记“存在类型”，即遵循一组约束的抽象装箱类型。出于源代码兼容性的考虑，默认情况下不会对这些类型进行诊断，但受限于带有 `Self` 或关联类型要求的协议的存在类型除外（因为这一点是在同一版本中引入的）：
```swift
protocol Foo {
  associatedtype Bar

  func foo(_: Bar)
}

protocol Baz {}

func pass(foo: Foo) {} // `any Foo` is required instead of `Foo`

func pass(baz: Baz) {} // no warning or error by default for source compatibility
```

当通过 `-enable-upcoming-feature ExistentialAny` 启用后，即将推出的语言特性 `ExistentialAny` 会对*所有*不带 `any` 的存在类型进行诊断：
```swift
func pass(baz: Baz) {} // `any Baz` required instead of `Baz`
```

这将在未来的某个语言模式中成为默认行为。


## 迁移

```sh
-enable-upcoming-feature ExistentialAny:migrate
```

为 `ExistentialAny` 启用迁移后，会添加修复建议，按要求在所有存在类型前面加上 `any`。迁移不会尝试将它们转换为泛型（`some`）类型。


## See Also

- [SE-0335：引入存在 `any`](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0335-existential-any.md)

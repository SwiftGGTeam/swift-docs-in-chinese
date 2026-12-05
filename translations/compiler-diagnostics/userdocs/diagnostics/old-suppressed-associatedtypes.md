# 从实验性的被抑制关联类型迁移（OldSuppressedAssociatedTypes）

[SE-503](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0503-suppressed-associated-types.md) 正式引入了定义带有 `~Copyable` 和/或 `~Escapable`（即“被抑制的”）关联类型的协议的能力，这放宽了对遵循该协议的类型的要求。在演进过程中，这项特性曾以名为 `SuppressedAssociatedTypes` 的实验性特性的形式存在过一个原型版本。**该实验性特性现已被弃用**，并且与 SE-503 中详述的最终被接受的版本在源代码上不兼容。

## 概述

本文档为这项实验性特性的用户提供概要性的指导，帮助他们更新代码，使其与 [SE-503](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0503-suppressed-associated-types.md) 兼容。关于被接受的功能的完整细节，请参阅该演进提案。

## 源代码变化

>原型实验性特性与 SE-503 之间的区别在于对被抑制的主关联类型的处理方式。
>
>因此，如果你的抑制只作用于**非**主关联类型（即没有在定义它们的协议的尖括号中提到的关联类型），那么就不需要修改源代码。

主关联类型是指在协议的尖括号中提到的那些关联类型：

```swift
protocol Mailbox<Items> {
  //            ^~~~~~~ declares that `Items` is a primary associated type
  
  associatedtype Items: ~Copyable
  associatedtype Generator: ~Copyable
  
  // ...
}
```

相对于原型，[SE-503](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0503-suppressed-associated-types.md) 会在原本没有默认要求的地方为主关联类型推断默认要求。这些默认要求会在协议的扩展中展开：

```swift
extension Mailbox {} // OLD
extension Mailbox where Items: ~Copyable {} // NEW
```

在写有涉及该协议的遵循要求的泛型上下文中，这些默认要求也会被展开。因此，为了保持现有的行为，你需要在这些上下文中，为由这些遵循要求引入的关联类型添加显式的抑制：

```swift
func foo<T>(..) where T: Mailbox {} // OLD
func foo<T>(..) where T: Mailbox, T.Items: ~Copyable {} // NEW

struct PostOffice<M: Mailbox> {} // OLD
struct PostOffice<M: Mailbox> where M.Items: ~Copyable {} // NEW
```


## ABI 变化

>本节只与那些分发预构建共享库，并且声明了带有被抑制主关联类型的公开协议的人有关。

由于推断出的默认要求，SE-503 的实现改变了泛型签名的修饰（mangling）方案。假设你有这样一个协议：

```swift
protocol Drink<Flavor> {
  associatedtype Flavor: ~Copyable
}
```
以及下面这两个函数，它们完全显式地说明了 `T.Flavor` 是否为 Copyable：

```swift
func foo<T: Drink>(_ t: T) where T.Flavor: Copyable {}
func bar<T: Drink>(_ t: T) where T.Flavor: ~Copyable {}
```

在这项特性的原型版本中，`bar` 的要求 `T.Flavor: ~Copyable` 是多余的，而 `foo` 的要求 `T.Flavor: Copyable` *不是*多余的，因此它会被包含在 `foo` 的修饰后符号中：

```
$s1X3fooyyxAA5DrinkRzs8Copyable6FlavorRpzlF ---> X.foo<A where A: X.Drink, A.Flavor: Swift.Copyable>(A) -> ()
$s1X3baryyxAA5DrinkRzlF ---> X.bar<A where A: X.Drink>(A) -> ()
```

在 SE-503 中，情况*几乎*反了过来。现在是 `foo` 的要求变得多余，而 `bar` 的修饰后符号现在会提到要求 `T.Flavor: ~Copyable`：

```
$s1X3fooyyxAA5DrinkRzlF ---> X.foo<A where A: X.Drink>(A) -> ()
$s1X3baryyxAA5DrinkRz6FlavorRj_zlF ---> X.bar<A where A: X.Drink, A.Flavor: ~Swift.Copyable>(A) -> ()
```

可以使用 `@abi`，像 `T.Flavor: Copyable` 那样生成 `bar` 的符号，从而保留它的旧符号：

```swift
// $s1X3baryyxAA5DrinkRzlF ---> X.bar<A where A: X.Drink>(A) -> ()
@abi(func bar<T: Drink>(_ t: T) where T.Flavor: Copyable)
func bar<T: Drink>(_ t: T) where T.Flavor: ~Copyable {}
```

但是，要保留 `foo` 的旧修饰后符号 `$s1X3fooyyxAA5DrinkRzs8Copyable6FlavorRpzlF`，就只能使用[脆弱的编译器内部特性](https://github.com/swiftlang/swift/blob/main/docs/StandardLibraryProgrammersManual.md#_silgen_name)。

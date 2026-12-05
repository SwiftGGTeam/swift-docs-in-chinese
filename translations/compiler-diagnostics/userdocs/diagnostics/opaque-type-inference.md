# 不透明结果类型的底层类型推断（OpaqueTypeInference）

## 概述

不透明结果类型是一种很有用的工具，可以对函数或下标的返回类型或属性的类型进行抽象。尽管不透明类型的具体底层类型对客户端是隐藏的，但编译器仍然会推断出它，并强制执行某些使用要求：

- 具有不透明类型的属性声明必须有初始化表达式或 getter，返回不透明类型的函数或下标必须至少有一条 `return` 语句：

```swift
let x: some Equatable // error: property declares an opaque return type, but has no initializer expression from which to infer an underlying type
let y: some Equatable = 42 // OK
let z: some Equatable { // Also OK
  return "hello, " + "world!"
}

func foo() -> some Equatable { // error: function declares an opaque return type, but has no return statements in its body from which to infer an underlying type
  fatalError("Unimplemented")
}

func bar() -> some Equatable { // OK
  fatalError("Unimplemented")
  return 42
}
```

- 不透明类型的底层类型必须是唯一的。换句话说，如果函数或下标返回一个不透明类型，那么它的主体中每一条 `return` 语句返回的值都必须具有相同的底层类型。

```swift
func foo(bar: Bool) -> some Equatable { // error: function declares an opaque return type, but the return statements in its body do not have matching underlying types
  if bar {
    return "hello, world!" // note: return statement has underlying type 'String'
  } else {
    return 1 // note: return statement has underlying type 'Int'
  }
}

func bar(baz: Bool) -> some Equatable { // OK, both branches of the if statement return a value of the same underlying type, Int.
  if baz {
    return 100
  } else {
    return 200
  }
}
```

- 返回不透明类型的函数可以是递归的。不过，这样的函数必须至少有一条 `return` 语句返回具体的底层类型，而不是该函数自身的不透明结果类型。此外，不能利用递归调用来创建无限递归的不透明类型。

```swift
func foo(_ x: Int) -> some Equatable { // error: function declares an opaque return type, but has no return statements in its body from which to infer an underlying type
  // Not allowed because there aren't any non-recursive returns to infer the underlying type from.
  return foo(x+1)
}

struct EquatableWrapper<T: Equatable>: Equatable { var value: T }
func foo() -> some Equatable { // error: function opaque return type was inferred as 'EquatableWrapper<some Equatable>', which defines the opaque type in terms of itself
  // Not allowed because the use of EquatableWrapper creates an infinitely recursive underlying type: EquatableWrapper<EquatableWrapper<EquatableWrapper<...>>>...>
  return EquatableWrapper(value: foo())
}

func bar(_ x: Int) -> some Equatable { // OK, the underlying type can be inferred from the second return statement.
  if x > 0 {
    return bar(x-1)
  } else {
    return x
  }
}
```

要进一步了解不透明结果类型，请参阅《Swift 编程语言》中的[不透明类型][opaque-types]一节。

## See Also

- [不透明类型][opaque-types]

[opaque-types]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/opaquetypes/

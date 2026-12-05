# 临时指针（TemporaryPointers）

## 概述

Swift 中的临时指针（也称短暂指针）是由隐式的函数实参转换引入的指针，它只在所在的函数调用的生命周期内有效。创建临时指针有以下几种方式：

- 通过使用 `&` 传递实参，进行 inout 到指针的转换：

  ```swift
  func foo(bar: UnsafePointer<Int>) { /*...*/ }
  var x: Int = 42
  foo(bar: &x)
  ```

  在上面的例子中，传给 `foo` 的 `bar` 是一个指向 `x` 的临时指针，它只在 `foo` 返回之前有效。

  并非所有 inout 到指针的转换都会产生临时指针。以 inout 方式传递全局变量和静态属性可以产生非临时指针，只要它们是存储型的且没有观察器。此外，如果它们是元组或结构体类型，那么它们中没有观察器的存储成员也可以作为非临时指针以 inout 方式传递。

- 使用字符串到指针的转换：

  ```swift
  func foo(bar: UnsafePointer<Int8>) { /*...*/ }
  var x: String = "hello, world!"
  foo(bar: x)
  ```

  在上面的例子中，传给 `foo` 的 `bar` 是一个临时指针，指向一个包含 `x` 的 UTF-8 码元的缓冲区，它只在 `foo` 返回之前有效。

- 使用数组到指针的转换：

  ```swift
  func foo(bar: UnsafePointer<Bool>) { /*...*/ }
  var x: [Bool] = [true, false, true]
  foo(bar: x)
  ```

  在上面的例子中，传给 `foo` 的 `bar` 是一个指向 `x` 中元素的临时指针，它只在 `foo` 返回之前有效。

临时指针只能作为实参传给那些不会存储该指针值、也不会以其他方式让它逃逸出函数作用域的函数。Swift 编译器能够诊断出部分（但不是全部）违反这条规则的情况。错误地使用临时指针、让它的生命周期超过所在的函数调用，会导致未定义行为。例如，考虑下面这段错误的代码：

```swift
var x = 42
let ptr = UnsafePointer(&x)
// Do something with ptr.
```

这段代码是无效的，因为 `UnsafePointer` 的构造器会存储它的实参，使其生命周期超过 `UnsafePointer` 构造器调用。这段代码应该改用 `withUnsafePointer`，在一个显式定义的作用域内访问指向 `x` 的指针：

```swift
var x = 42
withUnsafePointer(to: &x) { ptr in
  // Do something with ptr, but don't allow it to escape this closure!
}
```

需要注意的是，如果使用不当，`withUnsafe*` 系列函数同样可能导致未定义行为。例如，下面这段错误的代码与最初的临时指针示例是等价的：

```swift
var x = 42
let ptr = withUnsafePointer(to: &x) { $0 }
// Do something with ptr.
```

这段代码是无效的，因为指向 `x` 的指针只在 `withUnsafePointer` 返回之前有效，但它在被返回并赋值给 `ptr` 时逃逸出了闭包。

要进一步了解如何正确使用不安全指针 API，请参阅 Swift 标准库中 `UnsafePointer` 及相关类型的文档。

# 严格内存安全（StrictMemorySafety）

用于识别可能破坏内存安全的语言结构和库 API 的使用的警告，默认禁用。


## 概述

可以使用 `-strict-memory-safety` 编译器标志启用严格内存安全。Swift 中内存不安全代码的例子包括：

- 使用标注了 `@unsafe` 的函数或类型：
  ```swift
  func getPointee<T>(_ pointer: UnsafeMutablePointer<Int>, as type: T.Type) -> T {
    // reference to unsafe global function 'unsafeBitCast'
    return unsafeBitCast(pointer.pointee, to: type)
  }
  ```
- 使用涉及 `@unsafe` 类型的函数：
  ```swift
  func evilMalloc(size: Int) -> Int {
    // use of global function 'malloc' involves unsafe type 'UnsafeMutableRawPointer'
    return Int(bitPattern: malloc(size))
  }
  ```

- 使用某个用到了不安全语言特性的实体：

  ```swift
  // use of an unowned(unsafe) variable is not memory-safe
  unowned(unsafe) var parentNode: TreeNode<T>
  ```

- 定义一个其存储中包含不安全类型的类型：
  ```swift
  // struct MyTemporaryBuffer has storage involving unsafe types
  struct MyTemporaryBuffer<T> {
    private var storage: UnsafeBufferPointer<T>
  }
  ```

- 使用 `@unsafe` 操作来满足安全的协议要求：
  ```swift
  // conformance of 'MyType' to protocol 'CustomStringConvertible' involves unsafe code
  struct MyType: CustomStringConvertible {
    @unsafe var description: String {
      "I am unsafe!"
    }
  }
  ```

可以通过以下三种结构之一来确认不安全行为，从而抑制严格内存安全产生的警告：

* `unsafe` 表达式，用于确认给定表达式中存在内存不安全的代码，类似于 `try` 和 `await` 对于抛出函数和异步函数的作用：

  ```swift
  func evilMalloc(size: Int) -> Int {
    return unsafe Int(bitPattern: malloc(size))
  }
  ```

* `@unsafe` 特性，用于确认某个类型或遵循同样是不安全的：

  ```swift
  struct MyType: @unsafe CustomStringConvertible {
    @unsafe var description: String {
      "I am unsafe!"
    }
  }
  ```

* `@safe` 特性，用于表明某个实体封装了不安全行为，从而提供安全的接口：

  ```swift
  @safe struct MyTemporaryBuffer<T> {
    private var storage: UnsafeBufferPointer<T>
  }
  ```

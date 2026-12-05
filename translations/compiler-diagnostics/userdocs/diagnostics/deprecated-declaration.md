# 已弃用声明警告（DeprecatedDeclaration）

与已弃用 API 相关的警告。这些 API 可能会在未来的版本中被移除，应当替换为更新的替代方案。

## 概述

`DeprecatedDeclaration` 组涵盖以下警告：
- 使用了标注有 `@available(<platform>, deprecated: <version>)` 的函数
  ```swift
  @available(iOS, deprecated: 10.0)
  func oldFunction() {
    // This function is deprecated and should not be used.
  }

  oldFunction() // 'oldFunction()' is deprecated
  ```
- 使用了标注有 `@available(<platform>, deprecated: <version>, renamed: "<new name>")` 的函数
  ```swift
  @available(iOS, deprecated: 10.0, renamed: "newFunction")
  func oldFunction() {
    // This function is deprecated and should not be used.
  }

  oldFunction() // 'oldFunction()' is deprecated: renamed to 'newFunction'
  ```
- 当某个类型对协议的遵循被标记为已弃用时，将该类型用作该协议的实例
  ```swift
  struct S {}

  protocol P {}

  @available(*, deprecated)
  extension S: P {}

  func f(_ p: some P) {}

  func test() {
    f(S()) // Conformance of 'S' to 'P' is deprecated
  }
  ```
- 当某个协议要求的默认实现被标记为 `deprecated`，而遵循该协议的类型没有提供这个要求时
  ```swift
  protocol P {
    func f()
    func g()
  }

  extension P {
    @available(*, deprecated)
    func f() {}
    @available(*, deprecated, message: "write it yourself")
    func g() {}
  }

  struct S: P {} // deprecated default implementation is used to satisfy instance method 'f()' required by protocol 'P'
                // deprecated default implementation is used to satisfy instance method 'g()' required by protocol 'P': write it yourself
  ```
- 当某个协议要求已被弃用时
  ```swift
  struct S: Hashable {
    var hashValue: Int { // 'Hashable.hashValue' is deprecated as a protocol requirement; conform type 'S' to 'Hashable' by implementing 'hash(into:)' instead
      ...
    }
  }
  final class C: Executor {
    func enqueue(_ job: __owned Job) {} // 'Executor.enqueue(Job)' is deprecated as a protocol requirement; conform type 'C' to 'Executor' by implementing 'func enqueue(ExecutorJob)' instead
  }
  ```

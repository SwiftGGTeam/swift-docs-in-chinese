# 嵌入式 Swift 语言限制（EmbeddedRestrictions）

嵌入式 Swift（Embedded Swift）是 Swift 语言的一个子集，它对语言特性的使用施加了一些限制，以消除对 Swift 运行时的需求。这些限制由 `EmbeddedRestrictions` 诊断组来体现。

## 概述

嵌入式 Swift 的编译模型可以生成没有外部依赖的极小二进制文件，适用于各种受限环境，包括嵌入式（微控制器）和裸机环境（完全没有操作系统），以及底层环境（固件、内核、设备驱动程序、用户空间操作系统运行时的底层组件）。虽然绝大多数 Swift 语言特性都可以在嵌入式 Swift 中使用，但有些语言特性需要完整的 Swift 标准库和运行时，而这些在嵌入式 Swift 中是不可用的。

`EmbeddedRestrictions` 组中的诊断描述了那些不能在嵌入式 Swift 中使用的语言特性。其中包括：

* `weak` 和 `unowned` 引用，因为嵌入式 Swift 使用的是一种简化的引用计数模型，无法支持它们。例如：

      class Node {
        weak var parent: Node?    // error: attribute 'weak' cannot be used in Embedded Swift
      }

* 不支持动态转换到涉及协议的类型，因为嵌入式 Swift 不包含关于协议遵循的运行时元数据。例如：

      protocol P: AnyObject { }
      func casting(object: AnyObject) {
        if let p = object as? P { // error: cannot perform a dynamic cast to a type involving protocol 'P' in Embedded Swift
          // ...
        }
      }

* 类中的非 final 泛型方法。它们被禁止，是因为无法针对每一个可能的调用处进行特化。例如：

      class MyGenericClass<T> {
        func f<U>(value: U) { } // warning: generic instance method 'f(value:)' in a class must be 'final' in Embedded Swift

        func g() { } // okay, not generic relative to the class itself

        class func h() where T: P { } // warning: generic class method 'h()' in a class must be 'final' in Embedded Swift
      }

* 在协议类型的值上使用的泛型方法。它们被禁止，是因为无法针对每一个可能的调用处进行特化。例如：

      protocol P: AnyObject {
        func doNothing()
        func doSomething<T>(on value: T)
      }

      func testGenerics<Value: P>(value: value, i: Int) {
        value.doNothing()        // okay
        value.doSomething(on: i) // okay, always specialized
      }

      func testValuesOfProtocolType(value: any P, i: Int) {
        value.doNothing()        // okay
        value.doSomething(on: i) // warning: cannot use generic instance method 'doSomething(on:)' on a value of type 'any P' in Embedded Swift
      }

## See Also

- [嵌入式 Swift 愿景](https://github.com/swiftlang/swift-evolution/blob/main/visions/embedded-swift.md)

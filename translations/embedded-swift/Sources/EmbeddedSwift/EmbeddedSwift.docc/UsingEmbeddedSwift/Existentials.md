# 使用存在类型

了解嵌入式 Swift 中对存在类型的限制。

## 背景

Swift 中的存在类型（也称为“any”类型）是一种表示类型擦除值的方式，其实际类型在静态时未知，在运行时可以是遵循指定协议的任意类型。由于可能的类型大小不一，这种值的表示形式是一个“存在容器”，实际所表示的值要么内联存储（放得下时），要么以指向堆分配的指针形式间接存储。存在容器还有多种针对不同约束而优化的具体表示形式。例如，对于类约束的存在类型，值永远没有必要内联存储，因此容器的大小正好容纳一个指针。

由于嵌入式 Swift 要求所有泛型都完全特化，存在类型在嵌入式 Swift 中受到一定限制。具体来说，以下在非嵌入式 Swift 中允许的操作，在嵌入式 Swift 中是禁止的：

* 不能将值动态转换为存在类型。
* 不能在存在类型的值上调用泛型操作。
* 不能将存在类型的值“打开”为泛型值。

下面会更详细地介绍这些限制。此外，所有与嵌入式 Swift 限制相关的编译器诊断，都记录在 [`EmbeddedRestrictions`](https://docs.swiftgg.team/latest/documentation/diagnostics/embedded-restrictions/) 诊断组中。在非嵌入式 Swift 代码中也可以启用该诊断组，以帮助确保代码继续适用于嵌入式 Swift。

## 构造存在类型

嵌入式 Swift 允许并支持构造任何种类的存在类型：

```swift
protocol P { // ✅
    func genericFoo<T>(_ value: T)
}

extension Int: P { ... }
class Base: P { ... }
class Derived: Base { ... } // also conforms to P

let existential: any P = ... // ✅, can be initialized with an Int, Base, Derived, etc.
existential.foo() // ✅
```

嵌入式 Swift 中的存在类型允许使用“is”和“as!”/“as?”运算符，来检查存在类型中是否持有某个特定的具体类型（或其子类）：

```swift
let existential: any P = ...
if existential is Base { ... } // ✅
guard let concrete = existential as? Derived else { ... } // ✅
let concrete = existential as! Derived // ✅, and will trap at runtime if a different type is inside the existential
```

## 转换为存在类型的限制

存在类型只能由具体类型构造。不能通过从另一个类型转换的方式来构造存在类型。例如：

```swift
let existential: Any = ...

if let p = existential as? any P { ... } // ❌, cannot cast to existential type "any P"
let p = existential as! any P // ❌, cannot cast to existential type "any P"
```

同样的限制也适用于转换为存在元类型，例如：

```swift
let anyType: Any.Type
if let metaP = anyType as? (any Error).Type { ... } // ❌, cannot cast to existential metatype
let metaP = anyType as! (any Error).Type // ❌, cannot cast to existential metatype
```

## 在存在类型上使用泛型的限制

不能通过存在类型来调用协议或协议扩展中的无约束泛型方法。<doc:NonFinalGenericMethods> 中对此有深入介绍。例如：
```swift
protocol Q {
  func genericFoo<T>(t: T)
}

extension Q {
  func genericBar<T>(t: T) { }
}

let ex: any Q = ... // ✅
ex.genericFoo(t: 42) // ❌, genericFoo is an unbounded generic
ex.genericBar(t: 42) // ❌, genericBar is an unbounded generic
```

## 存在类型的替代方案

当无法使用存在类型，或者不希望使用存在类型时（例如，由于存在类型的间接访问导致了可观察到的性能下降或代码体积增加），可以考虑以下替代方案之一（它们各有不同的权衡，对代码结构的影响也不同）：

**(1) 避免使用存在类型，改用泛型**

```swift
protocol MyProtocol {
    func write<T>(t: T)
}

func usingProtocolAsGeneric(p: some MyProtocol) {
    p.write(t: 42) // ✅
}
```

**(2) 如果你只需要根据编译期配置使用不同的类型（例如，为单元测试使用模拟实现），请使用 #if 和类型别名：**
```swift
#if UNIT_TESTING
typealias HWAccess = MMIOBasedHWAccess
#else
typealias HWAccess = MockHWAccess
#endif

let v = HWAccess()
```

**(3) 如果只有少数几个紧密耦合的类型需要参与存在类型，请改用枚举：**
```swift
enum E {
    case type1(Type1)
    case type2(Type2)
    case type3(Type3)
}
```

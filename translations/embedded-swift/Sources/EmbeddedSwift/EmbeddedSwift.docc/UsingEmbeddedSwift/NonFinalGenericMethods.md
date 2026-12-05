# 限制非 final 泛型方法

了解为什么嵌入式 Swift 不允许使用无约束的泛型方法。

## 背景

嵌入式 Swift 依赖单态化来实现诸如不需要类型元数据之类的特性。单态化是对所有编译代码进行的强制特化——所有函数体中的类型都会被替换为具体类型，所有泛型都会被“编译掉”。这建立在自上而下传递类型信息的基础上，即从调用方传递给被调用方，并根据调用方提供的具体类型来特化被调用方。

这种从调用方传递类型信息的过程至关重要。如果由于某种原因无法进行，单态化也就无法进行。这就是嵌入式 Swift 对类中非 final 泛型方法施加限制的原因。

## 类中的非 final 泛型方法（用于基于子类化的派发）

在嵌入式 Swift 中，不允许在类中使用泛型类型并非来自类上下文本身的非 final 泛型方法。这是因为，保守起见，编译器必须假定可能存在重写了该方法的子类。这样一来，对函数调用进行单态化时就无法知道具体的目标类型。例如：

```swift
class MyClass {
  func write<T>(t: T) { /* implementation */ }
}

let instance: MyClass = ... // could be MyClass, or a subclass
instance.write(t: 42) // ❌
```

替代方案（它们各有不同的权衡，对代码结构的影响也不同）：

**(1) 将类设为 final（禁止子类化）：**

```swift
final class MyClass {
  func write<T>(t: T) { /* implementation */ }
}

let instance: MyClass = ... // can only be MyClass
instance.write(t: 42) // ✅
```

**(2) 将单个方法设为 final（禁止在子类中重写）：**

```swift
class MyClass {
  final func write<T>(t: T) { /* implementation */ }
}

let instance: MyClass = ... // could be MyClass, or a subclass
instance.write(t: 42) // ✅
```

**(3) 让类而不是方法成为泛型：**

```swift
class MyClass<T> {
  func write(t: T) { /* implementation */ }
}

let instance: MyClass = ... // can only be MyClass<Int>
instance.write(t: 42) // ✅
```

**(4) 使用重载来支持一组具体类型：**

```swift
class MyClass {
  func write(t: Int) { /* implementation */ }
  func write(t: Double) { /* implementation */ }
}

let instance: MyClass = ... // could be MyClass, or a subclass
instance.write(t: 42) // ✅
```

## 类中的非 final 泛型方法（用于基于存在类型的派发）

使用类约束的存在类型来派发方法调用时，也有类似的限制。由于在编译期无法静态得知目标类型，因此无法进行单态化。例如：

```swift
protocol MyProtocol: AnyObject {
    func write<T>(t: T)
}

// existential ("any") is a runtime type-erasing box, we cannot specialize the target
// function for T == Int.self because we don't know the concrete type of "p"
func usingProtocolAsExistential(p: any MyProtocol) {
    p.write(t: 42) // ❌
}
```

替代方案：

**(1) 避免使用存在类型，改用泛型**

```swift
protocol MyProtocol: AnyObject {
    func write<T>(t: T)
}

func usingProtocolAsGeneric(p: some MyProtocol) {
    p.write(t: 42) // ✅
}
```

**(2) 使用主要关联类型**

```swift
protocol MyProtocol<T>: AnyObject {
    associatedtype T
    func write(t: T)
}

func usingProtocolAsExistential(p: any MyProtocol<Int>) {
    p.write(t: 42) // ✅
}
```

**(3) 使用重载来支持一组具体类型：**

```swift
protocol MyProtocol: AnyObject {
    func write(t: Int)
    func write(t: Double)
}

func usingProtocolAsExistential(p: any MyProtocol) {
    p.write(t: 42) // ✅
}
```

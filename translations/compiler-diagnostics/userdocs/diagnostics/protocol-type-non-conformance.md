# 协议类型不能遵循协议（ProtocolTypeNonConformance）

## 概述

在 Swift 中，没有 `Self` 或关联类型要求的协议可以用作类型。你可以使用协议类型（也称为**存在类型**）的变量或常量，来保存任何遵循该协议的类型的值：

```swift
protocol Animal {
    func makeNoise()
    static var species: String { get }
}
struct Dog: Animal {
    func makeNoise() { print("Woof") }
    static var species: String = "Canus familiaris"
}
struct Cat: Animal {
    func makeNoise() { print("Meow") }
    static var species: String = "Felis catus"
}

var animal: Animal // `Animal` is used here as a type.
animal = Dog()
animal.makeNoise() // Prints "Woof".
animal = Cat()
animal.makeNoise() // Prints "Meow".
```

注意，你可以在 `Animal` 类型的值上调用方法 `makeNoise()`，就像在具体类型 `Dog` 或 `Cat` 的值上调用一样。然而，静态属性 `species` 对存在类型不可用：

```swift
print(Dog.species)    // Prints "Canus familiaris"
print(Cat.species)    // Prints "Felis catus"
print(Animal.species) // error: static member 'species' cannot be used...
```

由于一个类型只有在满足协议的*所有*要求时才遵循该协议，而存在类型 `Animal` 无法满足该协议对静态属性 `species` 的要求，因此它并不遵循协议 `Animal`：

```swift
func declareAnimalSpecies<T: Animal>(_ animal: T) {
    animal.makeNoise()
    print("My species is known as \(T.species)")
}

let dog = Dog()
declareAnimalSpecies(dog)
// Prints:
// "Woof"
// "My species is known as Canus familiaris"
declareAnimalSpecies(animal)
// error: protocol type 'Animal' cannot conform to 'Animal'...
```

一般来说，协议所要求的构造器、静态成员和关联类型，都只能通过遵循该协议的具体类型来使用。尽管 Swift 允许将要求构造器或静态成员的协议用作类型，但该类型*不会也不能*遵循协议本身。

目前，即使协议 `P` 不要求任何构造器或静态成员，存在类型 `P` 也不遵循 `P`（下文所述的例外情况除外）。这一限制使库作者能够向已有协议添加此类要求（构造器或静态成员），而不会破坏其用户的源代码。

## 例外情况

用作类型时，Swift 协议 `Error` 遵循其自身；没有静态要求的 `@objc` 协议也可以用作遵循其自身的类型。

## 替代方案

*确实*遵循协议的具体类型，可以提供与存在类型类似的功能。例如，标准库为 `Hashable` 值提供了 `AnyHashable` 类型。手动实现这种**类型擦除**可能需要了解所涉及的每个协议的语义要求，这超出了本文的讨论范围。

在某些场景下，你可以通过改写泛型 API、改用存在类型，从而完全避免手动类型擦除：

```swift
func declareAnimalSpeciesDynamically(_ animal: Animal) {
    animal.makeNoise()
    print("My species is known as \(type(of: animal).species)")
}

declareAnimalSpeciesDynamically(animal)
// Prints:
// "Meow"
// "My species is known as Felis catus"
```

（注意，由泛型参数 `T` 给出的值的*静态*类型，与通过调用 `type(of:)` 得到的值的*动态*类型是有区别的。例如，`animal` 的静态类型是 `Animal`，而它的动态类型是 `Cat`。因此，`declareAnimalSpecies(_:)` 和 `declareAnimalSpeciesDynamically(_:)` 这两个函数并不能完全相互替代。）

同样的技巧也可能适用于泛型类型的成员：

```swift
// Instead of...
struct Habitat<T: Animal> {
    var animal: T
}
// ...consider:
struct Habitat {
    var animal: Animal
}
```

关于使用存在类型的更多信息，请参阅《Swift 编程语言》中的[协议作为类型][protocols-as-types]。

## See Also

- [协议作为类型][protocols-as-types]

[protocols-as-types]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/protocols/#协议作为类型

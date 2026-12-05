# 存在类型与性能（ExistentialType）

## 概述

存在类型允许变量存储一个经过类型擦除的值（即具体类型在编译时未知、但已知遵循某个指定协议的值），从而实现运行时多态。

## 性能开销

为了适应运行时具体值在大小和布局上的差异，存在类型被实现为包含两个主要组成部分的容器：

1. 一个指向堆上分配的值的指针（不超过 24 字节的值会被内联存储）。
2. 一个见证表，用于提取具体类型并分派到相应的具体实现。

这种运行时抽象会带来性能损失，使得存在类型不适合用于性能关键的代码路径。

1. ***独占性强制检查***：存在容器向编译器隐藏了具体类型，使其无法静态验证 Swift 的[独占性法则](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0176-enforce-exclusive-access-to-memory.md)。这迫使编译器在每次访问时插入动态的运行时检查，以防止同时发生相互冲突的访问。这些检查会在运行时验证该存在值没有在其他地方被访问，如果违反了独占性，就可能导致运行时陷阱（trap）。在紧凑的循环或频繁访问存在值的属性或方法的性能关键路径中，这些动态独占性检查的开销会超过堆分配和动态分派二者的开销之和。存在类型的类型擦除特性，使得编译器尤其难以通过静态分析来优化掉这些检查。

2. ***引用计数***：在复制、移动和销毁操作期间，存在类型会借助见证表对引用计数的值（包括引用类型和值类型）执行 retain/release 操作。除了调用这些函数的开销之外，这种间接方式还会阻止引用计数逻辑被内联。

3. ***堆分配***：对于所有大于 24 字节的值，包括结构体这样的值类型，存在类型都会使用堆分配。堆分配的开销很大，而且通过指针访问堆上分配的值会带来间接访问的开销，还可能导致缓存未命中。

4. ***动态分派***：由于值的具体类型在编译时未知，存在类型上的方法调用总是通过见证表进行动态分派，即使对于非虚方法也是如此。除了通过见证表间接调用这些方法的开销之外，这种间接方式还会阻止函数内联和特化等标准的编译器优化。

## 替代方案

鉴于使用存在类型会带来显著的运行时开销，建议只在性能关键的代码中谨慎地使用存在类型，最好只在 API 边界处或性能不关键的异构集合中使用。消除存在类型使用的各种方案，都需要重新设计代码以避免运行时多态。

### 1. 具体类型

如果可能，将实现改为使用具体类型。可以利用函数重载，为每个具体类型分别实现同名的函数。在编译时知道确切的对象类型，就能启用全套的编译器优化。

```swift
protocol Editor { ... }
struct Emacs: Editor { ... }
struct Vim: Editor { ... }

func moveCursor(_ emacs: Emacs) { ... }
func moveCursor(_ vim: Vim) { ... }
```

### 2. 泛型约束

对于那些对遵循某个协议的所有具体类型都遵循同一模板的函数，可以使用[泛型约束](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/generics/#类型约束)，而不必借助函数重载来手动重复代码。编译器会为所有具体类型实例化这段代码，从而确保静态分派、内联、值类型的栈分配，以及其他会被动态分派的间接方式所阻碍的标准编译器优化。这对同构集合尤其有用。

```swift
func processEditors<T: Editor>(_ editors: [T]) {
    for editor in editors {
        editor.moveCursor()
    }
}

let editors: [Emacs] = [Emacs(), Emacs(), Emacs()]
processEditors(editors)
```

### 3. 不透明类型

如果所有路径上使用的都是同一个遵循某协议的具体类型，但这个具体类型需要保持隐藏，那么可以考虑使用[不透明类型](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/opaquetypes/)。不透明类型提供了灵活性，只要遵循同一个协议，就可以切换到不同的具体类型。由于编译器知道具体类型，代码不会产生任何存在容器的开销，方法调用也会被静态分派，除非不透明类型跨模块边界使用并且跨模块优化被禁用，或者函数无法被内联。

```swift
func instantiateBestEditor() -> some Editor {
    return Emacs()  // Compiler knows return type is Emacs
}

func getDeprecatedEditorPair() -> (some Editor, some Editor) {
    let vim1 = Vim()
    let vim2 = Vim()
    return (vim1, vim2)
}
```

### 4. 枚举类型

如果遵循某个协议的类型是一组已知的固定类型，并且客户端无法扩展，那么可以使用[枚举](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/enumerations/)来对该领域建模。对 `enum` 成员进行分派不会产生任何开销，因为它会被优化为跳转表。由于枚举是在栈上分配的，也不会因指针间接访问而造成性能损失。

```swift
enum Editor {
    case emacs(Emacs)
    case vim(Vim)

    func moveCursor() {
        switch self {
        case .emacs(let e): ...
        case .vim(let v): ...
        }
    }
}
```

### 5. 类型擦除

类型擦除是一种将受约束对象的具体类型隐藏在单一类型背后的技术。从概念上讲，这种技术需要在 Swift 中显式地实现类似见证表的功能，以模仿存在容器。这对异构集合尤其有用。在下面的例子中，我们打算在一个由 `Editor` 类型组成的异构集合上调用 `moveCursor`。因此，我们将所有 `Editor` 类型都包装在一个 `AnyEditor` 结构体中，这个结构体实现了一个泛型构造器来捕获具体类型，并在一个闭包中调用该类型的 `moveCursor` 实现。这种方法可以很容易地扩展到其他方法。虽然这段代码仍然会产生通过闭包调用方法的间接开销，但这种开销是可控的，并且可以限制在特定的方法上。

```swift
struct AnyEditor: Editor {
    private let _moveCursor: () -> Void

    init<T: Editor>(_ editor: T) {
        _moveCursor = { editor.moveCursor() }
    }

    func moveCursor() {
        _moveCursor()
    }
}

let editors: [AnyEditor] = [
    AnyEditor(Emacs()),
    AnyEditor(Vim())
]
```

## 总结

存在类型以性能为代价换取灵活性：值在堆上分配并通过指针间接访问，引用计数不会被内联，方法也会被动态分派。强烈建议重构代码中的热点路径，以消除运行时多态。使用具体类型、泛型约束或不透明类型，来确保类型在编译时已知。如果成员集合是固定且预先已知的，就使用枚举。对于异构集合，使用类型擦除。

# 数据竞争安全

了解 Swift 用来实现无数据竞争并发代码的基本概念。

传统上，可变状态必须通过谨慎的运行时同步来手动保护。借助锁和队列等工具，防止数据竞争完全取决于程序员。众所周知，这不仅很难做对，而且随着时间推移也很难一直保持正确。甚至仅仅判断是否*需要*同步就可能颇具挑战。最糟糕的是，不安全的代码并不能保证在运行时一定会失败。这样的代码往往看起来能正常工作，这可能是因为数据竞争所特有的那些错误且不可预测的行为，需要在非常特殊的条件下才会表现出来。

更正式地说，当一个线程访问某块内存，而另一个线程同时正在修改同一块内存时，就会发生数据竞争。Swift 6 语言模式通过在编译时防止数据竞争来消除这些问题。

> Important: 你可能在其他语言中接触过 `async`/`await` 和 actor 之类的结构。请格外注意，Swift 中这些概念与其他语言的相似之处可能只是表面上的。

## 数据隔离

Swift 的并发系统让编译器能够理解并验证所有可变状态的安全性。它通过一种称为*数据隔离*的机制来实现这一点。数据隔离保证了对可变状态的互斥访问。它是同步的一种形式，在概念上类似于锁。但与锁不同的是，数据隔离提供的保护发生在编译时。

Swift 程序员通过两种方式与数据隔离打交道：静态方式和动态方式。

*静态*一词用来描述不受运行时状态影响的程序元素。这些元素（例如函数定义）由关键字和注解组成。Swift 的并发系统是其类型系统的扩展。当你声明函数和类型时，你就是在静态地进行声明。隔离可以是这些静态声明的一部分。

然而，在某些情况下，仅靠类型系统无法充分描述运行时行为。例如一个暴露给 Swift 的 Objective-C 类型。这种在 Swift 代码之外做出的声明，可能无法为编译器提供足够的信息来确保安全使用。为了应对这些情况，Swift 还提供了额外的特性，让你可以动态地表达隔离要求。

无论是静态还是动态的数据隔离，都能让编译器保证你编写的 Swift 代码不存在数据竞争。

> Note: 关于使用动态隔离的更多信息，请参阅 <doc:IncrementalAdoption#动态隔离>

### 隔离域

数据隔离是用来保护共享可变状态的*机制*。但谈论一个独立的隔离单元往往也很有用。这被称为*隔离域*。一个特定的隔离域负责保护多少状态，差别可能很大。一个隔离域可能只保护单个变量，也可能保护整个子系统，比如用户界面。

隔离域的关键特点在于它所提供的安全性。可变状态在同一时刻只能从一个隔离域中访问。你可以把可变状态从一个隔离域传递到另一个隔离域，但绝不能从另一个隔离域并发地访问该状态。这一保证由编译器来验证。

即使你没有显式地定义，*所有*函数和变量声明都有一个明确定义的静态隔离域。这些隔离域总是属于以下三类之一：

1. 非隔离
2. 隔离到某个 actor 值
3. 隔离到某个全局 actor

### 非隔离

函数和变量不必属于某个显式的隔离域。事实上，没有隔离是默认情况，称为*非隔离（non-isolated）*。由于所有数据隔离规则都适用，非隔离代码无法修改受另一个隔离域保护的状态。

<!--
  REFERENCE
  "Sea", in the context of concurrency, is a reference to the WWDC 2022 session
  "Eliminate data races using Swift Concurrency".

  Types like Island, Chicken, and Pineapple are also featured in that video.

  https://developer.apple.com/wwdc22/110351
-->

```swift
func sailTheSea() {
}
```

这个顶层函数没有静态隔离，因此它是非隔离的。它可以安全地调用其他非隔离函数、访问非隔离变量，但不能访问来自其他隔离域的任何内容。

```swift
class Chicken {
    let name: String
    var currentHunger: HungerLevel
}
```

这是一个非隔离类型的例子。继承可能会对静态隔离产生影响。但这个简单的类没有父类，也没有遵循任何协议，因此它同样使用默认隔离。

数据隔离保证非隔离实体无法访问其他隔离域的可变状态。因此，从任何其他隔离域访问非隔离的函数和变量总是安全的。

### Actor

actor 为程序员提供了一种定义隔离域的方式，同时还可以定义在该隔离域内运行的方法。actor 的所有存储属性都隔离到包含它们的 actor 实例。

```swift
actor Island {
    var flock: [Chicken]
    var food: [Pineapple]

    func addToFlock() {
        flock.append(Chicken())
    }
}
```

在这里，每个 `Island` 实例都会定义一个新的隔离域，用来保护对其属性的访问。我们说方法 `Island.addToFlock` 隔离到 `self`。方法体可以访问与其共享同一隔离域的所有数据，因此可以同步访问 `flock` 属性。

actor 隔离可以有选择地禁用。如果你想把代码组织在一个隔离类型中，但又想退出随之而来的隔离要求，这就会很有用。非隔离方法不能同步访问任何受保护的状态。

```swift
actor Island {
    var flock: [Chicken]
    var food: [Pineapple]

    nonisolated func canGrow() -> PlantSpecies {
        // neither flock nor food are accessible here
    }
}
```

actor 的隔离域并不仅限于它自己的方法。接受 isolated 参数的函数，也可以访问 actor 隔离的状态，而无需任何其他形式的同步。

```swift
func addToFlock(of island: isolated Island) {
    island.flock.append(Chicken())
}
```

> Note: 关于 actor 的概述，请参阅《Swift 编程语言》中的 [Actor][Actors] 章节。

[Actors]: https://doc.swiftgg.team/documentation/the-swift-programming-language/concurrency/#Actors

### 全局 actor

全局 actor 具有普通 actor 的所有属性，此外还提供了一种将声明静态地分配到其隔离域的方法。这是通过与 actor 名称相匹配的注解来实现的。当一组类型都需要作为一个共享可变状态池进行互操作时，全局 actor 特别有用。

```swift
@MainActor
class ChickenValley {
    var flock: [Chicken]
    var food: [Pineapple]
}
```

这个类被静态隔离到 `MainActor`。这确保了对其可变状态的所有访问都在该隔离域中进行。

你同样可以使用 `nonisolated` 关键字退出这类 actor 隔离。与 actor 类型一样，这样做将不允许访问任何受保护的状态。

```swift
@MainActor
class ChickenValley {
    var flock: [Chicken]
    var food: [Pineapple]

    nonisolated func canGrow() -> PlantSpecies {
        // neither flock, food, nor any other MainActor-isolated
        // state is accessible here
    }
}
```

### 任务

`task`（任务）是程序中可以并发运行的工作单元。在 Swift 中，你无法在任务之外运行并发代码，但这并不意味着你必须总是手动启动一个任务。通常，异步函数不需要知道运行它们的是哪个任务。事实上，任务往往可以在更高的层级开始，比如在应用框架中，甚至在程序的入口点。

任务之间可以并发运行，但每个任务一次只执行一个函数。它们按顺序从头到尾运行代码。

```swift
Task {
    flock.map(Chicken.produce)
}
```

任务总是有一个隔离域。任务可以隔离到某个 actor 实例、某个全局 actor，也可以是非隔离的。这种隔离可以手动建立，也可以根据上下文自动继承。与所有其他 Swift 代码一样，任务的隔离决定了哪些可变状态是可访问的。

任务既可以运行同步代码，也可以运行异步代码。无论结构如何、涉及多少任务，同一隔离域中的函数都不能彼此并发运行。对于任何给定的隔离域，永远只会有一个任务在运行同步代码。

> Note: 更多信息请参阅《Swift 编程语言》中的[任务][Tasks]章节。

[Tasks]: https://doc.swiftgg.team/documentation/the-swift-programming-language/concurrency/#任务和任务组

### 隔离推断与继承

有很多方式可以显式地指定隔离。但在某些情况下，声明所在的上下文会通过*隔离推断*隐式地建立隔离。

#### 类

子类的隔离总是与其父类相同。

```swift
@MainActor
class Animal {
}

class Chicken: Animal {
}
```

由于 `Chicken` 继承自 `Animal`，`Animal` 类型的静态隔离也会隐式地应用于它。不仅如此，子类还不能改变这种隔离。所有 `Animal` 实例都已被声明为 `MainActor` 隔离的，这意味着所有 `Chicken` 实例也必须如此。

默认情况下，类型的静态隔离也会被推断到它的属性和方法上。

```swift
@MainActor
class Animal {
    // all declarations within this type are also
    // implicitly MainActor-isolated
    let name: String

    func eat(food: Pineapple) {
    }
}
```

> Note: 更多信息请参阅《Swift 编程语言》中的[继承][Inheritance]章节。

[Inheritance]: https://doc.swiftgg.team/documentation/the-swift-programming-language/inheritance/

#### 协议

协议遵循可能会隐式地影响隔离。然而，协议对隔离的影响取决于遵循是如何添加的。

```swift
@MainActor
protocol Feedable {
    func eat(food: Pineapple)
}

// inferred isolation applies to the entire type
class Chicken: Feedable {
}

// inferred isolation only applies within the extension
extension Pirate: Feedable {
}
```

协议的要求本身也可以是隔离的。这样就能更细粒度地控制遵循类型的隔离如何被推断。

```swift
protocol Feedable {
    @MainActor
    func eat(food: Pineapple)
}
```

无论协议如何定义、遵循如何添加，你都无法改变其他静态隔离机制。如果一个类型是全局隔离的，无论是显式声明的还是从父类推断而来的，都不能通过协议遵循来改变它。

> Note: 更多信息请参阅《Swift 编程语言》中的[协议][Protocols]章节。

[Protocols]: https://doc.swiftgg.team/documentation/the-swift-programming-language/protocols/

#### 函数类型

隔离*推断*让一个类型可以隐式地定义其属性和方法的隔离。但这些都是*声明*的例子。对于函数值，也可以通过隔离*继承*来实现类似的效果。

默认情况下，闭包隔离到它被创建时所在的上下文。例如：

```swift
@MainActor
class Model { ... }

@MainActor
class C {
    var models: [Model] = []

    func mapModels<Value>(
      _ keyPath: KeyPath<Model, Value>
    ) -> some Collection<Value> {
        models.lazy.map { $0[keyPath: keyPath] }
    }
}
```

在上面的代码中，传给 `LazySequence.map` 的闭包类型为 `@escaping (Base.Element) -> U`。这个闭包必须留在它最初被创建时所在的主 actor 上。这使得闭包可以捕获周围上下文中的状态，或调用其中的隔离方法。

可以与原始上下文并发运行的闭包，会通过后续章节介绍的 `@Sendable` 和 `sending` 注解来显式标记。

对于可能被并发求值的 `async` 闭包，闭包仍然可以捕获原始上下文的隔离。`Task` 构造器就使用了这一机制，使得给定的操作默认隔离到原始上下文，同时仍然允许显式指定隔离：

```swift
@MainActor
func eat(food: Pineapple) {
    // the static isolation of this function's declaration is
    // captured by the closure created here
    Task {
        // allowing the closure's body to inherit MainActor-isolation
        Chicken.prizedHen.eat(food: food)
    }

    Task { @MyGlobalActor in
        // this task is isolated to `MyGlobalActor`
    }
}
```

这里闭包的类型由 `Task.init` 定义。尽管该声明没有隔离到任何 actor，但除非显式写出某个全局 actor，否则这个新创建的任务会*继承*其外层作用域的 `MainActor` 隔离。函数类型提供了许多控制其隔离行为的机制，但默认情况下，它们的行为与其他类型完全相同。

> Note: 更多信息请参阅《Swift 编程语言》中的[闭包][Closures]章节。

[Closures]: https://doc.swiftgg.team/documentation/the-swift-programming-language/closures/

## 隔离边界

隔离域保护着它们的可变状态，但有用的程序需要的不仅仅是保护。它们必须相互通信和协调，通常需要来回传递数据。将值移入或移出隔离域，被称为*跨越*隔离边界。只有在不可能出现对共享可变状态的并发访问时，才允许值跨越隔离边界。

值可以通过异步函数调用直接跨越边界。当你调用一个具有*不同*隔离域的异步函数时，参数和返回值需要移动到那个隔离域中。值也可以在被闭包捕获时间接地跨越边界。闭包带来了许多潜在的并发访问机会。它们可以在一个隔离域中创建，然后在另一个隔离域中执行。它们甚至可以在多个不同的隔离域中执行。

### Sendable 类型

在某些情况下，某个特定类型的所有值都可以安全地跨越隔离边界传递，因为线程安全是该类型本身的属性。这由 `Sendable` 协议来表示。遵循 `Sendable` 意味着该类型是线程安全的，它的值可以在任意隔离域之间共享，而不会带来数据竞争的风险。

Swift 鼓励使用值类型，因为它们天生就是安全的。使用值类型时，程序的不同部分不可能持有对同一个值的共享引用。当你把一个值类型的实例传给函数时，该函数会拥有这个值自己独立的副本。由于值语义保证了不存在共享可变状态，当 Swift 中值类型的所有存储属性也都是 Sendable 时，该值类型就隐式地是 `Sendable` 的。不过，这种隐式遵循在定义它们的模块之外是不可见的。让一个类型成为 `Sendable` 是其公开 API 契约的一部分，必须始终显式地声明。

```swift
enum Ripeness {
    case hard
    case perfect
    case mushy(daysPast: Int)
}

struct Pineapple {
    var weight: Double
    var ripeness: Ripeness
}
```

在这里，`Ripeness` 和 `Pineapple` 类型都隐式地是 `Sendable` 的，因为它们完全由 `Sendable` 值类型组成。

> Note: 更多信息请参阅《Swift 编程语言》中的 [Sendable 类型][Sendable Types]章节。

[Sendable Types]: https://doc.swiftgg.team/documentation/the-swift-programming-language/concurrency/#可发送类型

#### 流敏感的隔离分析

`Sendable` 协议用来表达一个类型整体的线程安全性。但在某些情况下，某个非 `Sendable` 类型的特定*实例*正以安全的方式被使用。编译器通常能够通过一种称为[基于区域的隔离][RBI]的流敏感分析推断出这种安全性。

基于区域的隔离允许编译器在能够证明不会引入数据竞争时，让非 `Sendable` 类型的实例跨越隔离域。

```swift
func populate(island: Island) async {
    let chicken = Chicken()

    await island.adopt(chicken)
}
```

在这里，编译器能够正确地推断出：尽管 `chicken` 是非 `Sendable` 类型，但允许它进入 `island` 隔离域是安全的。然而，这种 `Sendable` 检查的例外本质上取决于周围的代码。如果之后引入了对 `chicken` 变量的任何不安全访问，编译器仍然会报错。

```swift
func populate(island: Island) async {
    let chicken = Chicken()

    await island.adopt(chicken)

    // this would result in an error
    chicken.eat(food: Pineapple())
}
```

[RBI]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0414-region-based-isolation.md

基于区域的隔离无需修改任何代码即可生效。但函数的参数和返回值也可以显式声明它们支持通过这一机制跨越隔离域。

```swift
func populate(island: Island, with chicken: sending Chicken) async {
    await island.adopt(chicken)
}
```

现在编译器可以保证，在所有调用处，`chicken` 参数都不会受到不安全的访问。这放宽了一个原本相当严格的约束。如果没有 `sending`，要实现这个函数，就只能要求 `Chicken` 先遵循 `Sendable`。

### actor 隔离的类型

actor 不是值类型，但由于它们在自己的隔离域中保护着自己的所有状态，因此跨越边界传递它们本质上是安全的。这使得所有 actor 类型都隐式地是 `Sendable` 的，即使它们的属性本身不是 `Sendable` 的。

```swift
actor Island {
    var flock: [Chicken]  // non-Sendable
    var food: [Pineapple] // Sendable
}
```

出于类似的原因，全局 actor 隔离的类型也隐式地是 `Sendable` 的。它们没有私有的、专用的隔离域，但它们的状态仍然受到某个 actor 的保护。

```swift
@MainActor
class ChickenValley {
    var flock: [Chicken]  // non-Sendable
    var food: [Pineapple] // Sendable
}
```

### 引用类型

与值类型不同，引用类型不能隐式地是 `Sendable` 的。虽然可以让它们成为 `Sendable`，但这样做会带来许多约束。要让一个类成为 `Sendable`，它必须不包含任何可变状态，并且所有不可变属性也必须是 `Sendable` 的。此外，编译器只能验证 final 类的实现。

```swift
final class Chicken: Sendable {
    let name: String
}
```

可以使用编译器无法推断的同步原语来满足 `Sendable` 的线程安全要求，例如使用特定于操作系统的结构，或者使用以 C/C++/Objective-C 实现的线程安全类型。这类类型可以标记为遵循 `@unchecked Sendable`，以向编译器承诺该类型是线程安全的。编译器不会对 `@unchecked Sendable` 类型执行任何检查，因此必须谨慎使用这种退出机制。

### 挂起点

当一个隔离域中的函数调用另一个隔离域中的函数时，任务可以在隔离域之间切换。跨越隔离边界的调用必须以异步方式进行，因为目标隔离域可能正忙于运行其他任务。在这种情况下，任务会被挂起，直到目标隔离域可用为止。关键在于，挂起点*不会*阻塞。当前的隔离域（以及它所运行的线程）会被释放出来去执行其他工作。Swift 并发运行时要求代码永远不要因等待未来的工作而阻塞，从而让系统始终能够向前推进。这消除了并发代码中死锁的一个常见来源。

```swift
@MainActor
func stockUp() {
    // beginning execution on MainActor
    let food = Pineapple()

    // switching to the island actor's domain
    await island.store(food)
}
```

潜在的挂起点在源码中用 `await` 关键字标记。它的存在表明该调用可能会在运行时挂起，但 `await` 并不强制挂起。被调用的函数可能只在特定的动态条件下才会挂起。用 `await` 标记的调用也可能实际上并不会挂起。

### 原子性

虽然 actor 确实能保证不发生数据竞争，但它们并不能确保跨越挂起点的原子性。并发代码经常需要将一系列操作作为一个原子单元一起执行，使其他线程永远看不到中间状态。需要具备这种属性的代码单元被称为*临界区*。

由于当前隔离域会被释放出来去执行其他工作，actor 隔离的状态在一次异步调用之后可能会发生变化。因此，你可以把显式标记潜在挂起点看作是一种表示临界区结束的方式。
```swift
func deposit(pineapples: [Pineapple], onto island: Island) async {
   var food = await island.food
   food += pineapples
   await island.store(food)
}
```

这段代码错误地假设，`island` actor 的 `food` 值在两次异步调用之间不会改变。临界区应该始终被组织为同步运行。

> Note: 更多信息请参阅《Swift 编程语言》中的[定义和调用异步函数][Defining and Calling Asynchronous Functions]章节。

[Defining and Calling Asynchronous Functions]: https://doc.swiftgg.team/documentation/the-swift-programming-language/concurrency/#定义和调用异步函数

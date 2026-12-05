# 常见编译器错误

识别、理解并解决在使用 Swift 并发时可能遇到的常见问题。

编译器所做的数据隔离保证会影响所有 Swift 代码。这意味着，即使是没有直接使用任何并发语言特性的 Swift 5 代码，完整的并发检查也可能暴露出潜在的问题。启用 Swift 6 语言模式后，其中一些潜在问题还可能变成错误。

启用完整检查后，许多项目可能会出现大量警告和错误。*不要*被它们吓倒！其中大多数问题都可以追溯到少得多的几个根本原因。而这些原因往往源自一些常见模式，它们不仅容易修复，而且在学习 Swift 并发系统的过程中也很有启发性。

## 不安全的全局变量和静态变量

全局状态（包括静态变量）可以在程序的任何地方访问。这种可见性使它们特别容易受到并发访问的影响。在有数据竞争安全之前，全局变量的使用模式依赖于程序员在没有编译器任何帮助的情况下，小心地以避免数据竞争的方式访问全局状态。

> Experiment: 这些代码示例以包的形式提供。你可以在 [Globals.swift][Globals] 中亲自尝试。

[Globals]: https://github.com/apple/swift-migration-guide/blob/main/Sources/Examples/Globals.swift

### Sendable 类型

```swift
var supportedStyleCount = 42
```

在这里，我们定义了一个全局变量。这个全局变量既是非隔离的，*又*可以从任何隔离域进行修改。在 Swift 6 模式下编译上面的代码，会产生一条错误信息：

```
1 | var supportedStyleCount = 42
  |              |- error: global variable 'supportedStyleCount' is not concurrency-safe because it is non-isolated global shared mutable state
  |              |- note: convert 'supportedStyleCount' to a 'let' constant to make the shared state immutable
  |              |- note: restrict 'supportedStyleCount' to the main actor if it will only be accessed from the main thread
  |              |- note: unsafely mark 'supportedStyleCount' as concurrency-safe if all accesses are protected by an external synchronization mechanism
2 |
```

两个具有不同隔离域的函数访问这个变量，就有发生数据竞争的风险。在下面的代码中，`printSupportedStyles()` 可能正在主 actor 上运行，同时另一个隔离域中正在调用 `addNewStyle()`：

```swift
@MainActor
func printSupportedStyles() {
    print("Supported styles: ", supportedStyleCount)
}

func addNewStyle() {
    let style = Style()

    supportedStyleCount += 1

    storeStyle(style)
}
```

解决这个问题的一种方法是改变该变量的隔离。

```swift
@MainActor
var supportedStyleCount = 42
```

这个变量仍然是可变的，但已经被隔离到一个全局 actor。现在所有访问都只能在一个隔离域中进行，而 `addNewStyle` 中的同步访问在编译时将是无效的。

如果这个变量本意是常量，从不会被修改，那么一个直接的解决方案就是把这一点告诉编译器。把 `var` 改为 `let` 后，编译器就可以静态地禁止修改，从而保证安全的只读访问。

```swift
let supportedStyleCount = 42
```

全局值也可以用计算属性来表示。如果这样的属性始终返回同一个常量值，那么就可观察到的值和效果而言，它在语义上等同于一个 `let` 常量：

```swift
var supportedStyleCount: Int {
    42
}
```

如果已经有某种同步机制以编译器不可见的方式保护着这个变量，你可以使用 `nonisolated(unsafe)` 禁用对 `supportedStyleCount` 的所有隔离检查。

```swift
/// This value is only ever accessed while holding `styleLock`.
nonisolated(unsafe) var supportedStyleCount = 42
```

只有当你使用锁或调度队列等外部同步机制小心地保护了对该变量的所有访问时，才应该使用 `nonisolated(unsafe)`。

### 非 Sendable 类型

在上面的例子中，变量是一个 `Int`，这是一种本身就是 `Sendable` 的值类型。全局的*引用*类型则带来了额外的挑战，因为它们通常不是 `Sendable` 的。

```swift
class WindowStyler {
    var background: ColorComponents

    static let defaultStyler = WindowStyler()
}
```

这个 `static let` 声明的问题与变量的可变性无关。问题在于 `WindowStyler` 是一个非 `Sendable` 类型，因此在隔离域之间共享它的内部状态是不安全的。

```swift
func resetDefaultStyle() {
    WindowStyler.defaultStyler.background = ColorComponents(red: 1.0, green: 1.0, blue: 1.0)
}

@MainActor
class StyleStore {
    var stylers: [WindowStyler]

    func hasDefaultBackground() -> Bool {
        stylers.contains { $0.background == WindowStyler.defaultStyler.background }
    }
}
```

在这里，我们看到两个函数可能会并发地访问 `WindowStyler.defaultStyler` 的内部状态。编译器只允许 `Sendable` 类型进行这类跨隔离的访问。一种选择是使用全局 actor 将该变量隔离到单个隔离域。另一种选择是，直接为它添加 `Sendable` 遵循也许是合理的。

## 协议遵循的隔离不匹配

协议定义了遵循类型必须满足的要求，其中也包括静态隔离。这可能会导致协议声明与遵循类型之间出现隔离不匹配。

这类问题有许多可能的解决方案，但它们往往需要权衡取舍。要选择合适的方法，首先需要理解*为什么*会出现不匹配。

> Experiment: 这些代码示例以包的形式提供。你可以在 [ConformanceMismatches.swift][ConformanceMismatches] 中亲自尝试。

[ConformanceMismatches]: https://github.com/apple/swift-migration-guide/blob/main/Sources/Examples/ConformanceMismatches.swift

### 未充分指定的协议

这类问题最常见的形式，出现在协议没有显式隔离的时候。在这种情况下，与所有其他声明一样，这意味着*非隔离*。非隔离的协议要求可以在任何隔离域中被泛型代码调用。如果该要求是同步的，那么遵循类型的实现访问 actor 隔离的状态就是无效的：

```swift
protocol Styler {
    func applyStyle()
}

@MainActor
class WindowStyler: Styler {
    func applyStyle() {
        // access main-actor-isolated state
    }
}
```

上面的代码在 Swift 6 模式下会产生以下错误：

```
 5 | @MainActor
 6 | class WindowStyler: Styler {
 7 |     func applyStyle() {
   |          |- error: main actor-isolated instance method 'applyStyle()' cannot be used to satisfy nonisolated protocol requirement
   |          `- note: add 'nonisolated' to 'applyStyle()' to make this instance method not isolated to the actor
 8 |         // access main-actor-isolated state
 9 |     }
```

有可能这个协议实际上*应该*是隔离的，只是还没有针对并发进行更新。如果先迁移遵循类型、为其添加正确的隔离，就会出现不匹配。

```swift
// This really only makes sense to use from MainActor types, but
// has not yet been updated to reflect that.
protocol Styler {
    func applyStyle()
}

// A conforming type, which is now correctly isolated, has exposed 
// a mismatch.
@MainActor
class WindowStyler: Styler {
}
```

#### 添加隔离

如果协议要求总是从主 actor 调用，那么添加 `@MainActor` 是最好的解决方案。

有两种方式可以将协议要求隔离到主 actor：

```swift
// entire protocol
@MainActor
protocol Styler {
    func applyStyle()
}

// per-requirement
protocol Styler {
    @MainActor
    func applyStyle()
}
```

用全局 actor 特性标记协议，会在遵循的整个作用域内推断出隔离。如果协议遵循不是在扩展中声明的，这可能会应用到整个遵循类型上。

按要求逐个隔离对 actor 隔离推断的影响范围更小，因为它只应用于该特定要求的实现。它不会影响协议扩展或遵循类型上其他方法的推断隔离。如果让遵循类型不一定都绑定到同一个全局 actor 是合理的，那么应该优先采用这种方法。

无论哪种方式，改变协议的隔离都可能影响遵循类型的隔离，并且可能会对使用该协议的泛型代码施加限制。

你可以使用 [`@preconcurrency`][Preconcurrency] 来逐步引入因在协议上添加全局 actor 隔离而产生的诊断。这样可以保持与尚未开始采用并发的使用方的源码兼容性。

[Preconcurrency]: <doc:LibraryEvolution#Preconcurrency-注解>

```swift
@preconcurrency @MainActor
protocol Styler {
    func applyStyle()
}
```

#### 异步要求

对于实现同步协议要求的方法，实现的隔离必须完全匹配。把一个要求变为*异步*的，可以为遵循类型提供更大的灵活性。

```swift
protocol Styler {
    func applyStyle() async
}
```

可以用一个隔离的方法来满足非隔离的 `async` 协议要求。

```swift
@MainActor
class WindowStyler: Styler {
    // matches, even though it is synchronous and actor-isolated
    func applyStyle() {
    }
}
```

上面的代码是安全的，因为泛型代码必须总是异步地调用 `applyStyle()`，这让隔离的实现能够在访问 actor 隔离的状态之前切换 actor。

然而，这种灵活性是有代价的。把一个方法改为异步的，可能会对每个调用处产生重大影响。除了需要异步上下文之外，参数和返回值都可能需要跨越隔离边界。这些加在一起，可能需要进行重大的结构性修改才能解决。这也许仍然是正确的解决方案，但即使只涉及少量类型，也应该先仔细考虑它的副作用。

#### Preconcurrency 遵循

Swift 提供了许多机制，帮助你渐进式地采用并发，并与尚未开始使用并发的代码进行互操作。无论是对于不归你所有的代码，还是对于归你所有但不容易修改的代码，这些工具都很有帮助。

用 `@preconcurrency` 注解协议遵循，可以抑制有关任何隔离不匹配的错误。

```swift
@MainActor
class WindowStyler: @preconcurrency Styler {
    func applyStyle() {
        // implementation body
    }
}
```

这会插入运行时检查，以确保遵循类的静态隔离始终得到强制执行。

> Note: 要进一步了解渐进式采用和动态隔离，请参阅[动态隔离][Dynamic Isolation]。

[Dynamic Isolation]: <doc:IncrementalAdoption#动态隔离>

### 隔离的遵循类型

到目前为止，我们介绍的解决方案都假设隔离不匹配的原因最终源自协议定义。但也有可能协议的静态隔离是恰当的，问题仅仅是由遵循类型引起的。

#### 非隔离

即使是一个完全非隔离的函数，也仍然可能有用。

```swift
@MainActor
class WindowStyler: Styler {
    nonisolated func applyStyle() {
        // perhaps this implementation doesn't involve
        // other MainActor-isolated state
    }
}
```

这种实现的限制在于，隔离的状态和函数都将变得不可用。这仍然可能是一个合适的解决方案，尤其是当该函数被用作与实例无关的配置来源时。

#### 通过代理遵循

可以使用一个中间类型来帮助解决静态隔离的差异。如果协议要求其遵循类型进行继承，这种做法会特别有效。
```swift
class UIStyler {
}

protocol Styler: UIStyler {
    func applyStyle()
}

// actors cannot have class-based inheritance
actor WindowStyler: Styler {
}
```

引入一个新类型来间接地遵循协议，可以让这种情况行得通。不过，这种解决方案需要对 `WindowStyler` 进行一些结构性修改，而这些修改也可能会波及依赖它的代码。

```swift
// class with necessary superclass
class CustomWindowStyle: UIStyler {
}

// now, the conformance is possible
extension CustomWindowStyle: Styler {
    func applyStyle() {
    }
}
```

在这里，我们创建了一个新类型，它可以满足所需的继承关系。如果该遵循只在 `WindowStyler` 内部使用，整合起来会最容易。

## 跨越隔离边界

只有当编译器能够证明不会引入数据竞争时，它才会允许一个值从一个隔离域移动到另一个隔离域。在可能跨越隔离边界的上下文中，尝试使用不满足这一要求的值，是一个非常常见的问题。而且由于库和框架可能会更新为使用 Swift 的并发特性，即使你的代码没有任何改动，这些问题也可能出现。

> Experiment: 这些代码示例以包的形式提供。你可以在 [Boundaries.swift][Boundaries] 中亲自尝试。

[Boundaries]: https://github.com/apple/swift-migration-guide/blob/main/Sources/Examples/Boundaries.swift

### 隐式 Sendable 的类型

许多值类型完全由 `Sendable` 属性组成。编译器会把这样的类型视为隐式 `Sendable` 的，但*仅限于*它们不是公开类型的情况。

```swift
public struct ColorComponents {
    public let red: Float
    public let green: Float
    public let blue: Float
}

@MainActor
func applyBackground(_ color: ColorComponents) {
}

func updateStyle(backgroundColor: ColorComponents) async {
    await applyBackground(backgroundColor)
}
```

`Sendable` 遵循是类型公开 API 契约的一部分，需要由你来声明。由于 `ColorComponents` 被标记为 `public`，它不会隐式地遵循 `Sendable`。这会导致以下错误：

```
 6 | 
 7 | func updateStyle(backgroundColor: ColorComponents) async {
 8 |     await applyBackground(backgroundColor)
   |           |- error: sending 'backgroundColor' risks causing data races
   |           `- note: sending task-isolated 'backgroundColor' to main actor-isolated global function 'applyBackground' risks causing data races between main actor-isolated and task-isolated uses
 9 | }
10 | 
```

一个直接的解决方案是让该类型显式地遵循 `Sendable`：

```swift
public struct ColorComponents: Sendable {
    // ...
}
```

即使添加 `Sendable` 遵循看起来微不足道，也应该始终谨慎行事。记住，`Sendable` 是对线程安全的保证，移除这一遵循是破坏 API 的改动。

### Preconcurrency 导入

即使另一个模块中的类型实际上是 `Sendable` 的，也并不总是能够修改它的定义。在这种情况下，你可以使用 `@preconcurrency import` 来降级诊断，直到该库更新为止。

```swift
// ColorComponents defined here
@preconcurrency import UnmigratedModule

func updateStyle(backgroundColor: ColorComponents) async {
    // crossing an isolation domain here
    await applyBackground(backgroundColor)
}
```

添加这个 `@preconcurrency import` 后，`ColorComponents` 仍然是非 `Sendable` 的。不过，编译器的行为会有所改变。使用 Swift 6 语言模式时，这里产生的错误会被降级为警告。而 Swift 5 语言模式则完全不会产生任何诊断。

### 潜在的隔离

有时，*表面上*对 `Sendable` 类型的需求，实际上可能是一个更根本的隔离问题的症状。一个类型需要是 `Sendable` 的唯一原因，就是为了跨越隔离边界。如果你能完全避免跨越边界，结果往往会更简单，也能更好地反映系统的真实本质。

```swift
@MainActor
func applyBackground(_ color: ColorComponents) {
}

func updateStyle(backgroundColor: ColorComponents) async {
    await applyBackground(backgroundColor)
}
```

`updateStyle(backgroundColor:)` 函数是非隔离的。这意味着它的非 `Sendable` 参数也是非隔离的。当调用 `applyBackground(_:)` 时，其实现会立即从这个非隔离域跨越到 `MainActor`。

由于 `updateStyle(backgroundColor:)` 直接与 `MainActor` 隔离的函数和非 `Sendable` 类型打交道，直接应用 `MainActor` 隔离可能更为合适。

```swift
@MainActor
func updateStyle(backgroundColor: ColorComponents) async {
    applyBackground(backgroundColor)
}
```

现在，非 `Sendable` 类型不再需要跨越任何隔离边界了。在这个例子中，这不仅解决了问题，还消除了对异步调用的需要。修复潜在的隔离问题，还有可能让 API 得到进一步简化。

像这样缺少 `MainActor` 隔离，是迄今为止最常见的潜在隔离形式。开发者在把它作为解决方案时犹豫不决，也是非常常见的情况。对于带有用户界面的程序来说，拥有大量 `MainActor` 隔离的状态是完全正常的。对于长时间运行的*同步*工作的顾虑，往往只需少量有针对性的 `nonisolated` 函数就能解决。

### 计算值

与其尝试把一个非 `Sendable` 类型跨越边界传递，也许可以改用一个创建所需值的 `Sendable` 函数。

```swift
func updateStyle(backgroundColorProvider: @Sendable () -> ColorComponents) async {
    await applyBackground(using: backgroundColorProvider)
}
```

在这里，`ColorComponents` 不是 `Sendable` 的也没有关系。通过使用一个能够计算该值的 `@Sendable` 函数，就完全绕开了缺乏可发送性的问题。

### sending 参数

如果编译器能够证明可以安全地进行，它就会允许非 `Sendable` 值跨越隔离边界。显式声明自己需要这一点的函数，可以在其实现中以更少的限制使用这些值。

```swift
func updateStyle(backgroundColor: sending ColorComponents) async {
    // this boundary crossing can now be proven safe in all cases
    await applyBackground(backgroundColor)
}
```

`sending` 参数确实会在调用处施加一些限制。但这仍然可能比添加 `Sendable` 遵循更容易，或者更合适。这种技巧对于你无法控制的类型同样适用。

### Sendable 遵循

在遇到与跨越隔离域相关的问题时，一种非常自然的反应就是尝试添加对 `Sendable` 的遵循。你可以通过四种方式让一个类型成为 `Sendable`。

#### 全局隔离

为任何类型添加全局隔离，都会使其隐式地成为 `Sendable`。

```swift
@MainActor
public struct ColorComponents {
    // ...
}
```

通过将这个类型隔离到 `MainActor`，来自其他隔离域的任何访问都必须以异步方式进行。这使得在隔离域之间安全地传递实例成为可能。

#### Actor

actor 隐式地遵循 `Sendable`，因为它们的属性受到 actor 隔离的保护。

```swift
actor Style {
    private var background: ColorComponents
}
```

除了获得 `Sendable` 遵循之外，actor 还会拥有自己的隔离域。这让它们可以在内部自由地使用其他非 `Sendable` 类型。这可能是一个主要优势，但也确实需要权衡取舍。

由于 actor 的隔离方法都必须是异步的，访问该类型的地方可能需要一个异步上下文。仅凭这一点，就足以让你谨慎地做出这样的改动。此外，传入或传出 actor 的数据本身可能也需要跨越隔离边界。这可能会导致需要更多的 `Sendable` 类型。

```swift
actor Style {
    private var background: ColorComponents

    func applyBackground(_ color: ColorComponents) {
        // make use of non-Sendable data here
    }
}
```

通过把非 Sendable 的数据*以及*对这些数据的操作都移到 actor 中，就不需要跨越任何隔离边界了。这为这些操作提供了一个 `Sendable` 的接口，可以从任何异步上下文中自由访问。

#### 手动同步

如果你有一个已经在进行手动同步的类型，可以通过将其 `Sendable` 遵循标记为 `unchecked`，向编译器表达这一点。

```swift
class Style: @unchecked Sendable {
    private var background: ColorComponents
    private let queue: DispatchQueue
}
```

你不必因为要与 Swift 的并发系统集成，就觉得非得去掉队列、锁或其他形式的手动同步不可。然而，大多数类型本身并不是线程安全的。一般来说，如果一个类型本身还不是线程安全的，那么尝试让它成为 `Sendable` 不应该是你的首选方法。先尝试其他技巧通常会更容易，只有在确实必要时才退而采用手动同步。

#### 追溯的 Sendable 遵循

你的依赖也可能会暴露一些使用手动同步的类型。这通常只能通过文档才能看出来。在这种情况下，同样可以添加 `@unchecked Sendable` 遵循。

```swift
extension ColorComponents: @retroactive @unchecked Sendable {
}
```

由于 `Sendable` 是一个标记协议，追溯遵循不会直接带来二进制兼容性问题。不过，仍然应该极其谨慎地使用它。使用手动同步的类型，其安全性可能附带一些条件或例外，这些可能与 `Sendable` 的语义并不完全一致。此外，对于属于系统公开 API 一部分的类型，使用这种技巧时要*格外*小心。

> Note: 要进一步了解追溯遵循，请参阅相关的 [Swift 演进提案][SE-0364]。

[SE-0364]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0364-retroactive-conformance-warning.md

#### Sendable 引用类型

引用类型也可以在没有 `unchecked` 限定符的情况下被验证为 `Sendable`，但这只会在非常特定的情况下进行。

要允许受检的 `Sendable` 遵循，一个类：

- 必须是 `final` 的
- 不能继承自 `NSObject` 以外的其他类
- 不能有任何非隔离的可变属性

```swift
public struct ColorComponents: Sendable {
    // ...
}

final class Style: Sendable {
    private let background: ColorComponents
}
```

遵循 `Sendable` 的引用类型，有时意味着使用值类型会更好。但在某些情况下，需要保留引用语义，或者需要与 Swift/Objective-C 混合代码库保持兼容。

#### 使用组合

要让一个引用类型成为 `Sendable.`，你不必只选择一种技巧。一个类型可以在内部使用多种技巧。

```swift
final class Style: Sendable {
    private nonisolated(unsafe) var background: ColorComponents
    private let queue: DispatchQueue

    @MainActor
    private var foreground: ColorComponents
}
```

`background` 属性由手动同步保护，而 `foreground` 属性则使用 actor 隔离。将这两种技巧结合起来，可以得到一个能更好地描述其内部语义的类型。这样做，该类型仍然可以继续利用编译器的自动隔离检查。

### 非隔离的初始化

actor 隔离的类型在非隔离上下文中初始化时，可能会带来问题。这种情况经常发生在该类型被用于默认值表达式或属性初始化表达式中时。

> Note: 这些问题也可能是[潜在的隔离](#潜在的隔离)或[未充分指定的协议](#未充分指定的协议)的症状。

在这里，非隔离的 `Stylers` 类型调用了一个 `MainActor` 隔离的构造器。

```swift
@MainActor
class WindowStyler {
    init() {
    }
}

struct Stylers {
    static let window = WindowStyler()
}
```

这段代码会导致以下错误：

```
 7 | 
 8 | struct Stylers {
 9 |     static let window = WindowStyler()
   |                `- error: main actor-isolated default value in a nonisolated context
10 | }
11 | 
```

全局隔离的类型有时在构造器中实际上并不需要引用任何全局 actor 的状态。把 `init` 方法标记为 `nonisolated` 后，就可以从任何隔离域中自由地调用它。这仍然是安全的，因为编译器仍然保证，任何*确实*被隔离的状态都只能从 `MainActor` 访问。

```swift
@MainActor
class WindowStyler {
    private var viewStyler = ViewStyler()
    private var primaryStyleName: String

    nonisolated init(name: String) {
        self.primaryStyleName = name
        // type is fully-initialized here
    }
}
```


在这个 `init` 方法中，仍然可以安全地访问所有 `Sendable` 属性。而非 `Sendable` 属性虽然不能访问，但仍然可以通过默认表达式进行初始化。

### 非隔离的反初始化

即使一个类型具有 actor 隔离，析构器也*总是*非隔离的。

```swift
actor BackgroundStyler {
    // another actor-isolated type
    private let store = StyleStore()

    deinit {
        // this is non-isolated
        store.stopNotifications()
    }
}
```

这段代码会产生以下错误：

```
error: call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context
 5 |     deinit {
 6 |         // this is non-isolated
 7 |         store.stopNotifications()
   |               `- error: call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context
 8 |     }
 9 | }
```

鉴于这个类型是一个 actor，这可能会让人感到意外，但这并不是一个新的约束。执行析构器的线程从来都没有得到过保证，只是 Swift 的数据隔离现在把这一事实暴露了出来。

通常，在 `deinit` 中进行的工作并不需要是同步的。一种解决方案是使用一个非结构化的 `Task`，先捕获隔离的值，然后再对其进行操作。使用这种技巧时，*至关重要*的是确保你不会捕获 `self`，即使是隐式捕获也不行。

```swift
actor BackgroundStyler {
    // another actor-isolated type
    private let store = StyleStore()

    deinit {
        // no actor isolation here, so none will be inherited by the task
        Task { [store] in
            await store.stopNotifications()
        }
    }
}
```

> Important: **永远不要**在 `deinit` 中延长 `self` 的生命周期。这样做会在运行时崩溃。

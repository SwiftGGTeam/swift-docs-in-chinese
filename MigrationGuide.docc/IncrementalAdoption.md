# 渐进式采用

了解如何将 Swift 并发特性渐进地引入你的项目。

将项目迁移到 Swift 6 语言模式通常是分阶段完成的。事实上，许多项目早在 Swift 6 推出之前就已经开始了这个过程。你可以继续*逐步*引入并发特性，并在此过程中解决遇到的各种问题。这样你就能在不打乱整个项目的情况下渐进地取得进展。

Swift 提供了许多语言特性和标准库 API，帮助你更轻松地进行渐进式采用。

## 包装基于回调的函数

接受一个函数并在完成时调用它的 API，是 Swift 中极其常见的模式。你可以为这类函数编写一个能在异步上下文中直接使用的版本。

```swift
func updateStyle(backgroundColor: ColorComponents, completionHandler: @escaping () -> Void) {
    // ...
}
```

这个函数通过回调来告知调用方它的工作已经完成。如果不查阅文档，调用方无法确定回调会在何时、在哪个线程上被调用。

你可以使用*续体*（continuation）将这个函数包装成一个异步版本。

```swift
func updateStyle(backgroundColor: ColorComponents) async {
    await withCheckedContinuation { continuation in
        updateStyle(backgroundColor: backgroundColor) {
            // ... do some work here ...

            continuation.resume()
        }
    }
}
```

> Note: 你必须注意*恰好一次*地*恢复*续体。如果你忘记调用它，调用它的任务将永远处于挂起状态。另一方面，多次恢复一个受检续体会导致预期中的崩溃，从而保护你免受未定义行为的影响。

有了异步版本，就不再有任何歧义了。函数完成后，执行总会在它开始时所在的同一上下文中恢复。

```swift
await updateStyle(backgroundColor: color)
// style has been updated
```

`withCheckedContinuation` 函数是[一系列标准库 API][continuation-apis] 之一，这些 API 的存在就是为了让非异步代码与异步代码能够相互衔接。

> Note: 在项目中引入异步代码可能会暴露出违反数据隔离检查的问题。要理解并解决这些问题，请参阅[跨越隔离边界][Crossing Isolation Boundaries]。

[Crossing Isolation Boundaries]: <doc:CommonProblems#跨越隔离边界>
[continuation-apis]: https://developer.apple.com/cn/documentation/swift/concurrency#continuations

## 动态隔离

使用注解和其他语言结构静态地表达程序的隔离，既强大又简洁。但如果不同时更新所有依赖，引入静态隔离可能会很困难。

动态隔离提供了运行时机制，你可以将其作为描述数据隔离的后备手段。在将 Swift 6 组件与另一个尚未更新的组件对接时，即使这些组件位于*同一个*模块内，它也可能是必不可少的工具。

### 仅限内部的隔离

假设你已经确定，项目中某个引用类型最适合用 `MainActor` 静态隔离来描述。

```swift
@MainActor
class WindowStyler {
    private var backgroundColor: ColorComponents

    func applyStyle() {
        // ...
    }
}
```

这种 `MainActor` 隔离在*逻辑上*可能是正确的。但如果这个类型还在其他尚未迁移的地方被使用，在这里添加静态隔离可能需要许多额外的改动。另一种做法是使用动态隔离来帮助控制影响范围。

```swift
class WindowStyler {
    @MainActor
    private var backgroundColor: ColorComponents

    func applyStyle() {
        MainActor.assumeIsolated {
            // use and interact with other `MainActor` state
        }
    }
}
```

在这里，隔离被内化到了类中。这样所有改动都局限在该类型内部，你可以在不影响该类型任何使用方的情况下进行修改。

然而，这种技巧的一个主要缺点是，该类型真正的隔离要求仍然是不可见的。使用方无法根据这个公开 API 判断自己是否需要修改，以及应该如何修改。你应该只把这种方法当作临时解决方案，并且只在用尽其他办法之后才使用它。

### 仅限使用处的隔离

如果把隔离完全限制在一个类型内部并不现实，你可以改为扩展隔离范围，使其仅覆盖该类型 API 的使用处。

为此，首先对类型应用静态隔离，然后在所有使用的地方使用动态隔离：

```swift
@MainActor
class WindowStyler {
    // ...
}

class UIStyler {
    @MainActor
    private let windowStyler: WindowStyler
    
    func applyStyle() {
        MainActor.assumeIsolated {
            windowStyler.applyStyle()
        }
    }
}
```

结合使用静态隔离和动态隔离，可以成为让改动范围保持渐进的有力工具。

### 显式的 MainActor 上下文

`assumeIsolated` 方法是同步的，它的作用是在假设不成立时阻止执行，从而把运行时的隔离信息恢复到类型系统中。`MainActor` 类型还有一个方法，可以用来在异步上下文中手动切换隔离。

```swift
// type that should be MainActor, but has not been updated yet
class PersonalTransportation {
}

await MainActor.run {
    // isolated to the MainActor here
    let transport = PersonalTransportation()
    
    // ...
}
```

记住，静态隔离可以让编译器既验证切换隔离的过程，又能在需要时自动完成切换。即使与静态隔离结合使用，也可能很难判断什么时候真正需要 `MainActor.run`。虽然 `MainActor.run` 在迁移过程中可能很有用，但不应该用它来代替静态地表达系统的隔离要求。最终目标仍然应该是为 `PersonalTransportation` 应用 `@MainActor`。

## 缺失的注解

动态隔离为你提供了在运行时表达隔离的工具。但你可能还会发现，你需要描述未迁移模块中缺失的其他并发属性。

### 未标记的 Sendable 闭包

闭包的可发送性会影响编译器如何为闭包体推断隔离。一个实际上确实跨越了隔离边界、却*缺少* `Sendable` 注解的回调闭包，违反了并发系统的一个关键不变量。

```swift
// definition within a pre-Swift 6 module
extension JPKJetPack {
    // Note the lack of a @Sendable annotation
    static func jetPackConfiguration(_ callback: @escaping () -> Void) {
        // Can potentially cross isolation domains
    }
}

@MainActor
class PersonalTransportation {
    func configure() {
        JPKJetPack.jetPackConfiguration {
            // MainActor isolation will be inferred here
            self.applyConfiguration()
        }
    }

    func applyConfiguration() {
    }
}
```

如果 `jetPackConfiguration` 可能会在另一个隔离域中调用它的闭包，那么这个闭包必须标记为 `@Sendable`。如果一个未迁移的模块还没有这样做，就会导致错误的 actor 推断。这段代码可以顺利编译，但会在运行时崩溃。

> Note: 编译器不可能检测或诊断出编译器可见信息的*缺失*。

要绕过这个问题，你可以手动为闭包添加 `@Sendable.` 注解。这会阻止编译器推断出 `MainActor` 隔离。由于编译器现在知道 actor 隔离可能会改变，它会要求在调用处创建一个任务，并在任务中使用 await。

```swift
@MainActor
class PersonalTransportation {
    func configure() {
        JPKJetPack.jetPackConfiguration { @Sendable in
            // Sendable closures do not infer actor isolation,
            // making this context non-isolated
            Task {
                await self.applyConfiguration()
            }
        }
    }

    func applyConfiguration() {
    }
}
```

另外，也可以使用 `-disable-dynamic-actor-isolation` 编译器标志为模块禁用运行时隔离断言。这会抑制所有动态 actor 隔离的运行时强制检查。

> Warning: 使用这个标志时应当谨慎。禁用这些运行时检查将允许违反数据隔离的情况发生。

## 将 DispatchSerialQueue 与 actor 集成

默认情况下，actor 用来调度和执行工作的机制是由系统定义的。不过你可以重写它来提供自定义实现。`DispatchSerialQueue` 类型内置了对这一功能的支持。

```swift
actor LandingSite {
    private let queue = DispatchSerialQueue(label: "something")

    nonisolated var unownedExecutor: UnownedSerialExecutor {
        queue.asUnownedSerialExecutor()
    }

    func acceptTransport(_ transport: PersonalTransportation) {
        // this function will be running on queue
    }
}
```

如果你想把某个类型迁移到 actor 模型，同时保持与依赖 `DispatchQueue` 的代码的兼容性，这会很有用。

## 向后兼容性

需要牢记的是，静态隔离作为类型系统的一部分，会影响你的公开 API。但你可以用一种方式迁移你自己的模块，在为 Swift 6 改进其 API 的同时，*不会*破坏任何现有的使用方。

假设 `WindowStyler` 是公开 API。你已经确定它确实应该是 `MainActor` 隔离的，但又希望确保对使用方的向后兼容性。

```swift
@preconcurrency @MainActor
public class WindowStyler {
    // ...
}
```

以这种方式使用 `@preconcurrency`，会将该隔离标记为有条件的：只有当使用方模块也启用了完整检查时才生效。这样可以保持与尚未开始采用 Swift 6 的使用方的源码兼容性。

## 依赖

通常，你无法控制那些需要作为依赖导入的模块。如果这些模块尚未采用 Swift 6，你可能会遇到难以解决甚至无法解决的错误。

使用未迁移的代码会导致许多不同种类的问题。`@preconcurrency` 注解可以帮助解决其中许多情况：

- [非 Sendable 类型][Non-Sendable types]
- [协议遵循隔离][protocol-conformance isolation]不匹配

[Non-Sendable types]: <doc:CommonProblems#非-Sendable-类型>
[protocol-conformance isolation]: <doc:CommonProblems#协议遵循的隔离不匹配>

## C/Objective-C

你可以使用注解为你的 C 和 Objective-C API 暴露 Swift 并发支持。这是通过 Clang 的[并发相关注解][clang-annotations]实现的：

[clang-annotations]: https://clang.llvm.org/docs/AttributeReference.html#customizing-swift-import

```
__attribute__((swift_attr(“@Sendable”)))
__attribute__((swift_attr(“@_nonSendable”)))
__attribute__((swift_attr("nonisolated")))
__attribute__((swift_attr("@UIActor")))
__attribute__((swift_attr("sending")))

__attribute__((swift_async(none)))
__attribute__((swift_async(not_swift_private, COMPLETION_BLOCK_INDEX))
__attribute__((swift_async(swift_private, COMPLETION_BLOCK_INDEX)))
__attribute__((__swift_async_name__(NAME)))
__attribute__((swift_async_error(none)))
__attribute__((__swift_attr__("@_unavailableFromAsync(message: \"" msg "\")")))
```

如果项目可以导入 Foundation，那么可以使用 `NSObjCRuntime.h` 中提供的以下注解宏：

```
NS_SWIFT_SENDABLE
NS_SWIFT_NONSENDABLE
NS_SWIFT_NONISOLATED
NS_SWIFT_UI_ACTOR
NS_SWIFT_SENDING

NS_SWIFT_DISABLE_ASYNC
NS_SWIFT_ASYNC(COMPLETION_BLOCK_INDEX)
NS_REFINED_FOR_SWIFT_ASYNC(COMPLETION_BLOCK_INDEX)
NS_SWIFT_ASYNC_NAME
NS_SWIFT_ASYNC_NOTHROW
NS_SWIFT_UNAVAILABLE_FROM_ASYNC(msg)
```

### 处理 Objective-C 库中缺失的隔离注解

在 SDK 和其他 Objective-C 库逐步采用 Swift 并发的过程中，它们往往需要把以前只在文档中说明的约定编写成代码。例如，在 Swift 并发出现之前，API 经常需要用“这个方法总是会在主线程上被调用”之类的注释来说明它们的线程行为。

Swift 并发让我们能够把这些代码注释转变为由编译器和运行时强制执行的隔离检查，当你采用这类 API 时，Swift 就会对其进行验证。

例如，虚构的 `NSJetPack` 协议通常会在主线程上调用它所有的委托方法，因此现在它已变为 MainActor 隔离的。

库作者可以使用 `NS_SWIFT_UI_ACTOR` 特性将其标记为 MainActor 隔离，这等同于在 Swift 中使用 `@MainActor` 注解一个类型：

```swift
NS_SWIFT_UI_ACTOR
@protocol NSJetPack // fictional protocol
  // ...
@end
```

因此，这个协议的所有成员方法都会继承 `@MainActor` 隔离，而对于大多数方法来说，这是正确的。

然而，在这个例子中，我们来看一个以前在文档中这样描述的方法：

```objc
NS_SWIFT_UI_ACTOR // SDK author annotated using MainActor in recent SDK audit
@protocol NSJetPack // fictional protocol
/* Return YES if this jetpack supports flying at really high altitude!
 
 JetPackKit invokes this method at a variety of times, and not always on the main thread. For example, ...
*/
@property(readonly) BOOL supportsHighAltitude;

@end
```

由于外层类型上的注解，这个方法的隔离被意外地推断为 `@MainActor`。尽管它在文档中明确说明了不同的线程策略（它可能会、也可能不会在主 actor 上被调用），但在方法上标注这些语义时却被意外遗漏了。

这是虚构的 JetPackKit 库中的一个注解问题。具体来说，这个方法缺少一个 `nonisolated` 注解，而这个注解本可以告诉 Swift 正确的、预期的执行语义。

采用这个库的 Swift 代码可能是这样的：

```swift
@MainActor
final class MyJetPack: NSJetPack {
  override class var supportsHighAltitude: Bool { // runtime crash in Swift 6 mode
    true
  }
}
```

上面的代码会因为一项运行时检查而崩溃。当我们从 Objective-C 中不使用 Swift 并发的领域进入 Swift 时，这项检查旨在确保我们确实是在主 actor 上执行。

自动检测这类问题，并在违反预期时于运行时崩溃，是 Swift 6 的一项特性。如果放任这类问题不加诊断，可能会导致真正难以察觉的数据竞争，并破坏 Swift 6 关于数据竞争安全的承诺。

这类故障会包含类似下面这样的回溯信息：

```
* thread #5, queue = 'com.apple.root.default-qos', stop reason = EXC_BREAKPOINT (code=1, subcode=0x1004f8a5c)
  * frame #0: 0x00000001004..... libdispatch.dylib`_dispatch_assert_queue_fail + 120
    frame #1: 0x00000001004..... libdispatch.dylib`dispatch_assert_queue + 196
    frame #2: 0x0000000275b..... libswift_Concurrency.dylib`swift_task_isCurrentExecutorImpl(swift::SerialExecutorRef) + 280
    frame #3: 0x0000000275b..... libswift_Concurrency.dylib`Swift._checkExpectedExecutor(_filenameStart: Builtin.RawPointer, _filenameLength: Builtin.Word, _filenameIsASCII: Builtin.Int1, _line: Builtin.Word, _executor: Builtin.Executor) -> () + 60
    frame #4: 0x00000001089..... MyApp.debug.dylib`@objc static JetPack.supportsHighAltitude.getter at <compiler-generated>:0
    ...
    frame #10: 0x00000001005..... libdispatch.dylib`_dispatch_root_queue_drain + 404
    frame #11: 0x00000001005..... libdispatch.dylib`_dispatch_worker_thread2 + 188
    frame #12: 0x00000001005..... libsystem_pthread.dylib`_pthread_wqthread + 228
```

> Note: 当你遇到这样的问题，并通过查阅文档和 API 注解确定某处注解有误时，解决问题根源的最佳方式是将问题反馈给库的维护者。

可以看到，运行时在调用中注入了一项执行器检查，而（检查是否运行在 MainActor 上的）调度队列断言失败了。这可以防止隐蔽且难以调试的数据竞争。

对于这个问题，正确的长期解决方案是由库来修复该方法的注解，将其标记为 `nonisolated`：

```objc
// Solution in the library providing the API:
@property(readonly) BOOL supportsHighAltitude NS_SWIFT_NONISOLATED;
````

在库修复其注解问题之前，你可以使用一个正确标记为 `nonisolated` 的方法来实现（witness）该方法，就像这样：

```swift
// Solution in adopting client code, wishing to run in Swift 6 mode:
@MainActor
final class MyJetPack: NSJetPack {
  // Correct
  override nonisolated class var supportsHighAltitude: Bool {
    true
  }
}
```

这样 Swift 就知道不去检查“该方法需要主 actor 隔离”这个不正确的假设。


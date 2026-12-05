# 库演进

在为库 API 添加并发注解的同时，保持源码兼容性和 ABI 兼容性。

`@MainActor` 和 `@Sendable` 这类并发注解可能会影响源码兼容性和 ABI 兼容性。库作者在为现有 API 添加注解时，应当了解这些影响。

## Preconcurrency 注解

`@preconcurrency` 特性可以直接用在库 API 上，用来逐步引入在编译时检查的新并发要求，同时不会破坏客户端的源码兼容性或 ABI 兼容性：

```swift
@preconcurrency @MainActor
struct S { ... }

@preconcurrency
public func performConcurrently(
  completion: @escaping @Sendable () -> Void
) { ... }
```

客户端不需要使用 `@preconcurrency import` 就能让这些新错误被降级。如果客户端以最低限度的并发检查进行构建，来自 `@preconcurrency` API 的错误将被抑制。如果客户端以完整的并发检查或 Swift 6 语言模式进行构建，这些错误将被降级为警告。

为了保证 ABI 兼容性，`@preconcurrency` 在对符号名进行修饰（mangle）时不会带上任何并发注解。如果某个 API 在引入时就带有一些并发注解，后来又更新为包含额外的并发注解，那么仅仅应用 `@preconcurrency` 不足以保持原有的名称修饰。当你需要更精确地控制并发注解的名称修饰时，可以使用 `@_silgen_name`。

注意，所有从 C、C++ 和 Objective-C 导入的 API 都会被自动视为 `@preconcurrency`。始终可以使用 `__attribute__((__swift_attr__("<attribute name>")))` 为这些 API 应用并发特性，而不会破坏源码兼容性或 ABI 兼容性。

## Sendable

### 具体类型上的遵循

为具体类型添加 `Sendable` 遵循（包括条件遵循），在实践中通常是源码兼容的改动。

**源码和 ABI 均兼容**：

```diff
-public struct S
+public struct S: Sendable
```

与其他任何遵循一样，如果具体类型满足了更特化的要求，添加对 `Sendable` 的遵循可能会改变重载决议。不过，一个基于 `Sendable` 遵循进行重载的 API，不太可能以破坏源码兼容性或程序行为的方式改变类型推断。

为具体类型（而不是它的某个类型参数）添加 `Sendable` 遵循，始终是 ABI 兼容的改动。

### 泛型要求

为泛型类型或函数添加 `Sendable` 遵循要求是源码不兼容的改动，因为它会对客户端传入的泛型实参施加限制。

**源码和 ABI 均不兼容**：

```diff
-public func generic<T>
+public func generic<T> where T: Sendable
```

**解决方法**：对类型或函数声明应用 `@preconcurrency`，将要求未满足的错误降级为警告，并保持 ABI：

```swift
@preconcurrency
public func generic<T> where T: Sendable { ... }
```

### 函数类型

与泛型要求一样，为函数类型添加 `@Sendable` 是源码和 ABI 均不兼容的改动：

**源码和 ABI 均不兼容**：

```diff
-public func performConcurrently(completion: @escaping () -> Void)
+public func performConcurrently(completion: @escaping @Sendable () -> Void)
```

**解决方法**：对外层的函数声明应用 `@preconcurrency`，将要求未满足的错误降级为警告，并保持 ABI：

```swift
@preconcurrency
public func performConcurrently(completion: @escaping @Sendable () -> Void)
```

## 主 actor 注解

### 协议和类型

为协议或类型声明添加 `@MainActor` 注解是源码和 ABI 均不兼容的改动。

**源码和 ABI 均不兼容**：

```diff
-public protocol P
+@MainActor public protocol P

-public class C
+@MainActor public class C
```

为协议和类型声明添加 `@MainActor` 比其他并发注解的影响范围更广，因为 `@MainActor` 注解可能会在整个客户端代码中被推断出来，包括协议遵循、子类和扩展方法。

对协议或类型声明应用 `@preconcurrency`，会根据并发检查的级别将 actor 隔离错误降级。然而，如果 `@preconcurrency @MainActor` 注解可能会在客户端代码的其他声明上被推断出来，那么 `@preconcurrency` 就不足以为客户端保持 ABI 兼容性。例如，考虑客户端库中的以下 API：

```swift
extension P {
  public func onChange(action: @escaping @Sendable () -> Void)
}
```

如果事后为 `P` 添加 `@preconcurrency @MainActor` 注解，这些注解会在该扩展方法上被推断出来。如果该扩展方法同时也属于一个有 ABI 兼容性约束的库，那么 `@preconcurrency` 会从名称修饰中去掉所有与并发相关的注解。在客户端库中，可以通过显式应用合适的隔离来绕过这个问题，例如：

```swift
extension P {
  nonisolated public func onChange(action: @escaping @Sendable () -> Void)
}
```

用于精确控制声明 ABI 的语言功能目前[仍在开发中][ABIAttr]。

[ABIAttr]: https://forums.swift.org/t/pitch-controlling-the-abi-of-a-declaration/75123

### 函数声明和函数类型

为函数声明或函数类型添加 `@MainActor` 是源码和 ABI 均不兼容的改动。

**源码和 ABI 均不兼容**：

```diff
-public func runOnMain()
+@MainActor public func runOnMain()

-public func performConcurrently(completion: @escaping () -> Void)
+public func performConcurrently(completion: @escaping @MainActor () -> Void)
```

**解决方法**：对外层的函数声明应用 `@preconcurrency`，将要求未满足的错误降级为警告，并保持 ABI：

```swift
@preconcurrency @MainActor
public func runOnMain() { ... }

@preconcurrency
public func performConcurrently(completion: @escaping @MainActor () -> Void) { ... }
```

## `sending` 参数和结果

为结果添加 `sending` 会解除客户端代码中的限制，它始终是源码和 ABI 均兼容的改动：

**源码和 ABI 均兼容**：

```diff
-public func getValue() -> NotSendable
+public func getValue() -> sending NotSendable
```

然而，为参数添加 `sending` 会对调用方施加更多限制。

**源码和 ABI 均不兼容**：

```diff
-public func takeValue(_: NotSendable)
+public func takeValue(_: sending NotSendable)
```

目前没有办法在不破坏源码兼容性的前提下，为参数逐步引入新的 `sending` 注解。

### 用 `sending` 替换 `@Sendable`

在闭包参数上将现有的 `@Sendable` 注解替换为 `sending`，是源码兼容但 ABI 不兼容的改动。

**源码兼容，ABI 不兼容**：

```diff
-public func takeValue(_: @Sendable @escaping () -> Void)
+public func takeValue(_: sending @escaping () -> Void)
```

**解决方法**：为参数添加 `sending` 会改变名称修饰，因此任何采用都必须使用 `@_silgen_name` 来保持原有的名称修饰。在参数位置采用 `sending` 时，必须保持参数的所有权约定。如果参数已经有显式的所有权修饰符，就不需要额外的注解。对于除构造器以外的所有函数，请使用 `__shared sending` 来保持所有权约定：

```swift
public func takeValue(_: __shared sending NotSendable)
```

对于构造器，`sending` 会保持默认的所有权约定，因此在构造器参数上采用 `sending` 时不需要指定所有权修饰符：

```swift
public class C {
  public init(ns: sending NotSendable)
}
```

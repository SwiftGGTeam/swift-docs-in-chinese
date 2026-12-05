# 为嵌入式 Swift 进行条件编译

使用条件编译在嵌入式 Swift 与完整 Swift 之间共享代码。

## 概述

让源代码既能在常规 Swift 下编译，也能在嵌入式 Swift 下编译，这通常很有用。为此可以使用以下语法（但请注意，与嵌入式 Swift 的其他部分一样，它是实验性的，可能会发生变化，并且不被视为源代码稳定）：

```swift
func sayHello() {
  #if hasFeature(Embedded)
  print("I'm Embedded Swift")
  #else
  print("I'm regular Swift")
  #endif
}
```

此外，你还可以使用一个特性（同样是实验性的，且不保证源代码稳定），让整个函数、类型和其他声明在嵌入式 Swift 中不可用。这对于显式标记你自己的代码（以及整个类型和遵循）特别有用，这些代码依赖于嵌入式 Swift 中不可用的特性，例如 Any 类型或 Codable——在不可用的上下文中，明确允许使用这些特性：

```swift
@_unavailableInEmbedded
func useAny(_: Any) { ... }

@_unavailableInEmbedded
extension MyStruct: Codable {
  ...
}
```

# 尾随闭包的实参匹配（TrailingClosureMatching）

## 概述

当使用尾随闭包向函数传递一个或多个实参时，第一个尾随闭包的实参标签总是被省略：

```swift
func animate(
  withDuration duration: Double,
  animations: () -> Void,
  completion: (() -> Void)? = nil
) { /* ... */ }

animate(withDuration: 0.3) /* `animations:` is unwritten. */ {
  // Animate something.
} completion: {
  // Completion handler.
}
```

有时，一个无标签的尾随闭包实参可以与多个函数形参匹配。在 Swift 5.3 之前，编译器会使用**反向扫描规则**来匹配无标签的尾随闭包，即从形参列表的末尾向前扫描，直到找到一个可以接受闭包实参的形参（函数类型、无约束的泛型类型、`Any` 等）：

```swift
animate(withDuration: 0.3) {
  // Animate something?
  // The compiler matches this to the `completion` parameter.
}
// error: missing argument for parameter 'animations' in call
```

在这个例子中我们遇到了编译错误，因为反向扫描规则将尾随闭包匹配到了 `completion` 形参，而不是 `animations` 形参，尽管 `completion` 有默认值而 `animations` 没有。

Swift 5.3 引入了新的**正向扫描规则**，它会（在匹配完非尾随实参之后）从左到右将尾随闭包与函数形参进行匹配。在许多情况下，这会带来更可预测、更易于理解的行为。按照新规则，上例中的无标签闭包会被匹配到 `animations` 形参，这正符合大多数用户的预期：

```swift
animate(withDuration: 0.3) {
  // Animate something.
} // `completion` has the default value `nil`.
```

在正向扫描以匹配无标签的尾随闭包实参时，编译器会跳过任何在**结构上不类似**函数类型的形参，并且还会应用一种**启发式规则**，跳过那些不需要实参的形参，转而选择后面需要实参的形参（见下文）。这些规则使得上例 API 的一个修改版本（其中 `withDuration` 有默认值）也能用起来很顺手：

```swift
func animate(
  withDuration duration: Double = 1.0,
  animations: () -> Void,
  completion: (() -> Void)? = nil
) { /* ... */ }

animate {
  // Animate something.
  //
  // The closure is not matched to `withDuration` but to `animations` because
  // the first parameter doesn't structurally resemble a function type.
  //
  // If, in place of `withDuration`, there is a parameter with a default value
  // that does structurally resemble a function type, the closure would still be
  // matched to `animations` because it requires an argument while the first
  // parameter does not.
}
```

为了保持 Swift 5 中的源代码兼容性，当编译器遇到只有一个尾随闭包的函数调用时，它会尝试*同时*应用新的正向扫描规则和旧的反向扫描规则。如果正向扫描和反向扫描产生了*不同的有效*实参到形参的匹配，编译器会优先采用反向扫描规则的结果，并发出警告。要消除这个警告，请改写该函数调用，不使用尾随闭包语法，而是显式地为该实参加上标签。

## 在结构上类似函数类型

如果以下两个条件都成立，则一个形参在结构上类似函数类型：

- 该形参不是 `inout` 的，并且
- 该形参的**调整后类型**是函数类型。

形参的调整后类型，是指该形参在函数声明中出现的类型，在透过所有类型别名之后，再进行以下三项额外调整得到的类型：

1. 如果该形参是 `@autoclosure`，则在进行第二项调整之前，使用该形参所声明的（函数）类型的结果类型。
2. 如果该形参是可变参数，则查看其基础元素类型。
3. 移除所有外层的“可选”类型。

## 跳过形参的启发式规则

为了保持源代码兼容性，正向扫描规则在匹配尾随闭包实参时会应用一种额外的启发式规则。如果：

- 按照正向扫描规则将与无标签尾随闭包实参匹配的那个形参不需要实参（因为它是可变参数或有默认实参），*并且*
- 在该形参*之后*存在*确实*需要实参的形参，并且这些形参出现在第一个标签与*下一个*尾随闭包（如果有的话）的标签相匹配的形参之前，

那么编译器不会将无标签的尾随闭包与该形参匹配，而是会检查下一个形参，看是否应将其与无标签的尾随闭包匹配，如下例所示：

```swift
func showAlert(
  message: String,
  onPresentation: (() ->  Void)? = nil,
  onDismissal: () -> Void
) { /* ... */ }

// `onPresentation` does not require an argument, but `onDismissal` does, and
// there is no subsequent trailing closure labeled `onDismissal`.
// Therefore, the unlabeled trailing closure is matched to `onDismissal`.
showAlert(message: "Hello, World!") {
  // On dismissal action.
}

// Although `onPresentation` does not require an argument, there are no
// subsequent parameters that require an argument before the parameter whose
// label matches the next trailing closure (`onDismissal`).
// Therefore, the unlabeled trailing closure is matched to `onPresentation`.
showAlert(message: "Hello, World!") {
  // On presentation action.
} onDismissal: {
  // On dismissal action.
}
```

## See Also

- [SE-0279：多个尾随闭包](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0279-multiple-trailing-closures.md)
- [SE-0286：尾随闭包的正向扫描匹配](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0286-forward-scan-trailing-closures.md)

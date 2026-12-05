# 性能提示（PerformanceHints）

## 概述

`PerformanceHints` 诊断组提供可选启用的指导，用于识别那些带有不明显运行时性能开销的语言结构和代码模式。这些诊断旨在帮助编写性能关键代码的开发者，对所使用的抽象做出明智的决定，并揭示那些对于非专家 Swift 程序员而言、仅凭源代码可能看不出来的隐藏开销。

该诊断组**默认关闭**。可以使用 `-Wwarning PerformanceHints` 将其作为警告启用，或使用 `-Werror PerformanceHints` 将其升级为错误。

## 子组

`PerformanceHints` 组包含以下子组，每个子组也都可以单独启用或控制：

- <doc:existential-type>：对存在类型（`any Protocol`）的使用发出警告，这类类型会带来堆分配、引用计数、独占性检查以及动态派发的开销。

- <doc:return-type-implicit-copy>：当函数或闭包返回 `Array` 或 `Dictionary` 值时发出警告，因为这会导致集合发生隐式的堆分配复制。

- <doc:untyped-throws>：对无类型的 `throws` 声明发出警告，因为使用 `any Error` 会在每次 `throw` 时产生一次堆分配。

例如，只将 `UntypedThrows` 检查作为警告启用：

```
-Wwarning UntypedThrows
```

或者，将所有性能提示作为错误启用，但保持 `UntypedThrows` 为警告：

```
-Werror PerformanceHints -Wwarning UntypedThrows
```

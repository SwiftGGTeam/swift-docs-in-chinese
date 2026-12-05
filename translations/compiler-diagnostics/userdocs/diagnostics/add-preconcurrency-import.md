# 添加 @preconcurrency 导入（AddPreconcurrencyImport）

## 概述

给导入添加 `@preconcurrency`，可以抑制或降级源自被导入模块的、与 `Sendable` 相关的诊断。

如果一个模块是在 Swift 并发引入之前编写的，它的类型可能没有 `Sendable` 遵循。使用 `@preconcurrency` 导入这样的模块，会告诉编译器以更宽松的方式对待该模块中缺失的 `Sendable` 遵循：在 `minimal` 和 `targeted` 严格并发模式下抑制警告，在 `complete` 模式下把错误降级为警告。

要消除这条警告，请给导入声明添加 `@preconcurrency`：

```swift
@preconcurrency import NonStrictModule
```

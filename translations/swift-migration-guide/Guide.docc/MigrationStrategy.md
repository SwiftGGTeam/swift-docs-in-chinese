# 迁移策略

开始将你的项目迁移到 Swift 6 语言模式。

在模块中启用完整的并发检查后，编译器可能会报告大量数据竞争安全问题。出现数百甚至数千条警告并不罕见。面对如此多的问题，尤其是在你刚开始学习 Swift 数据隔离模型的时候，这可能会让人觉得难以克服。

**不要慌**。

你常常会发现，只需少量改动就能取得实质性的进展。而在这个过程中，你对 Swift 并发系统工作方式的理解也会同样迅速地加深。

> Important: 本指南不应被视为一种推荐做法。你完全可以放心地采用其他方法。

## 策略

本文档概述了一种通用策略，可以作为不错的起点。没有哪一种方法能适用于所有项目。

这种方法包含三个关键步骤：

- 选择一个模块
- 在 Swift 5 下启用更严格的检查
- 处理警告

这个过程本质上是*迭代式*的。即使只在一个模块中做出一处改动，也可能对整个项目的状态产生很大影响。

## 从外层开始

从项目中最外层的根模块开始可能会更容易。根据定义，它不是任何其他模块的依赖。在这里所做的改动只会产生局部影响，从而可以把工作控制在一定范围内。

不过，你的改动并不*必须*局限在这个模块内。在你控制之下的依赖中，如果存在[不安全的全局状态][Global]或[可轻易满足 `Sendable` 的类型][Sendable]，它们可能就是整个项目中许多警告的根源。这些往往是最值得优先关注的地方。

[Global]: <doc:CommonProblems#不安全的全局变量和静态变量>
[Sendable]: <doc:CommonProblems#隐式-Sendable-的类型>

## 使用 Swift 5 语言模式

将一个没有任何检查的 Swift 5 项目直接迁移到 Swift 6 语言模式，可能会相当有挑战性。作为替代，你可以在保持 Swift 5 模式的同时，渐进地启用更多 Swift 6 的检查机制。这样问题只会以警告的形式出现，在你推进迁移的过程中，构建和测试都能保持正常运行。

首先，启用一个即将推出的并发特性。这样你就可以一次只专注于*某一类*问题。

提案        | 描述 | 特性标志
:-----------|-------------|-------------
[SE-0401][] | 移除由属性包装器引起的 actor 隔离推断 | `DisableOutwardActorInference`
[SE-0412][] | 全局变量的严格并发检查 | `GlobalConcurrency`
[SE-0418][] | 为方法和键路径字面量推断 `Sendable` | `InferSendableFromCaptures`

[SE-0401]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0401-remove-property-wrapper-isolation.md
[SE-0412]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0412-strict-concurrency-for-global-variables.md
[SE-0418]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0418-inferring-sendable-for-methods.md

这些特性可以独立启用，启用顺序也不限。

在处理完即将推出的特性标志所揭示的问题之后，下一步就是为模块[启用完整检查][CompleteChecking]。这会打开编译器其余所有的数据隔离检查。

[CompleteChecking]: <doc:EnableDataRaceSafety>

## 处理警告

在排查警告时，你应该遵循一条指导原则：**如实表达当前的状态**。不要急于通过重构代码来解决问题。

你会发现，尽量减少为达到完整并发检查下无警告状态所需的改动量是有好处的。完成这一步之后，再把你所使用的那些不安全的退出机制当作线索，寻找后续重构的机会，引入更安全的隔离机制。

> Note: 要进一步了解如何处理常见问题，请参阅 <doc:CommonProblems>。

## 迭代

起初，你很可能会使用一些技巧来禁用或绕过数据隔离问题。当你觉得某个较高层级的模块已经到了可以暂停的地步时，就转向它的某个需要变通处理的依赖。

你不必消除所有警告才能继续前进。记住，有时非常小的改动也会产生显著的影响。一旦某个依赖更新完成，你随时可以回到原来的模块。

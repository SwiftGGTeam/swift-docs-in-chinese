# 迁移到 Swift 6

@Metadata {
  @TechnologyRoot
}

@Options(scope: global) {
  @AutomaticSeeAlso(disabled)
  @AutomaticTitleHeading(disabled)
  @AutomaticArticleSubheading(disabled)
}

## 概述

Swift 的并发系统在 [Swift 5.5](https://swift.swiftgg.team/blog/swift-5.5-released/) 中引入，它让异步代码和并行代码更易于编写和理解。在 Swift 6 语言模式下，编译器现在能够保证并发程序不存在数据竞争。启用后，以前可选的编译器安全检查会变为必需。

是否采用 Swift 6 语言模式完全由你决定，并且可以逐个 target 进行设置。使用旧模式构建的 target，以及暴露给 Swift 的其他语言代码，都可以与已迁移到 Swift 6 语言模式的模块互操作。

你可能一直在随着并发特性的推出而渐进式地采用它们，也可能一直在等待 Swift 6 发布后再开始使用。无论你的项目处于这个过程的哪个阶段，本指南都会提供相关概念和实用帮助，让迁移更加顺利。

你会在这里找到以下内容的文章和代码示例：

- 解释 Swift 数据竞争安全模型所使用的概念。
- 概述一种开始迁移的可行方式。
- 展示如何为 Swift 5 项目启用完整的并发检查。
- 演示如何启用 Swift 6 语言模式。
- 介绍解决常见问题的策略。
- 提供渐进式采用的技巧。

> Important: Swift 6 语言模式需要*主动选择启用*。如果不修改配置，现有项目不会切换到这种模式。
>
> *编译器版本*和*语言模式*是有区别的。Swift 6 编译器支持四种不同的语言模式：“6”、“5”、“4.2”和“4”。

### 参与贡献

本指南仍在积极开发中。你可以在[代码仓库][repository]中查看源码、完整的代码示例，并了解如何参与贡献。我们非常欢迎以下形式的贡献：

- 提交 [issue][issues]，以涵盖特定的代码模式或补充指南的章节
- 发起 pull request，改进现有内容或添加新内容
- 审阅他人的 [pull request][pull requests]，检查文字和代码示例的清晰度与正确性

更多信息请参阅[贡献][contributing]文档。

[repository]: https://github.com/apple/swift-migration-guide
[issues]: https://github.com/apple/swift-migration-guide/issues
[pull requests]: https://github.com/apple/swift-migration-guide/pulls
[contributing]: https://github.com/apple/swift-migration-guide/blob/main/CONTRIBUTING.md

## Topics

- <doc:DataRaceSafety>
- <doc:MigrationStrategy>
- <doc:EnableDataRaceSafety>
- <doc:CommonProblems>
- <doc:IncrementalAdoption>
- <doc:FeatureMigration>
- <doc:SourceCompatibility>
- <doc:LibraryEvolution>

### 深入了解 Swift 并发

- <doc:RuntimeBehavior>

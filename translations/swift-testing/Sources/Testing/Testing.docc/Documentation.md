# ``Testing``

<!-- NOTE: The link above must match the module name, not the package name. -->

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023–2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

为你的 Swift 包和 Xcode 项目创建并运行测试。

## 概述

借助 Swift Testing，你可以利用 Swift 编程语言强大而富有表现力的能力，以更少的代码、更有把握地开发测试。该库与 Swift 包管理器的测试工作流无缝集成，支持灵活的测试组织方式、可自定义的元数据以及可扩展的测试执行。

- 只需一个特性，几乎可以在任何地方定义测试函数。
- 利用 Swift 的类型系统，将相关测试分组为层级结构。
- 与 Swift 并发无缝集成。
- 在大范围的输入上对测试函数进行参数化。
- 根据运行时条件动态启用测试。
- 在进程内并行运行测试。
- 使用标签对测试进行分类。
- 将 bug 直接与验证其修复或复现其问题的测试关联起来。

#### 相关视频

- [认识 Swift Testing](https://developer.apple.com/videos/play/wwdc2024/10179)
- [深入了解 Swift Testing](https://developer.apple.com/videos/play/wwdc2024/10195)

## Topics

### 基础

- <doc:DefiningTests>
- <doc:OrganizingTests>
- <doc:MigratingFromXCTest>
- ``Test(_:_:)``
- ``Test``
- ``Suite(_:_:)``

### 测试参数化

- <doc:ParameterizedTesting>
- ``Test(_:_:arguments:)-8kn7a``
- ``Test(_:_:arguments:_:)``
- ``Test(_:_:arguments:)-3rzok``
- ``CustomTestArgumentEncodable``
<!-- - ``Test/Parameter`` -->
- ``Test/Case``

### 行为验证

- <doc:Expectations>
- <doc:known-issues>

### 测试自定义

- <doc:Traits>

### 值的描述与反射

- <doc:describing-values>
- ``CustomTestReflectable``
- ``CustomTestStringConvertible``

### 数据收集

- <doc:Attachments>

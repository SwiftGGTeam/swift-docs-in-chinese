# Trait

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023–2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

为测试函数和套件添加注解，并自定义它们的行为。

## 概述

将内置 trait 传给测试函数或套件类型，可以为测试套件和测试函数添加注释、进行归类、分类，以及修改它们的运行时行为。实现 ``TestTrait`` 和 ``SuiteTrait`` 协议，可以创建你自己的类型来自定义测试的行为。

## Topics

### 自定义运行时行为

- <doc:EnablingAndDisabling>
- <doc:LimitingExecutionTime>
- ``Trait/enabled(if:_:sourceLocation:)``
- ``Trait/enabled(_:sourceLocation:_:)``
- ``Trait/disabled(_:sourceLocation:)``
- ``Trait/disabled(if:_:sourceLocation:)``
- ``Trait/disabled(_:sourceLocation:_:)``
- ``Trait/timeLimit(_:)-4kzjp``

### 串行或并行运行测试

- <doc:Parallelization>
- ``Trait/serialized``

### 为测试添加注解

- <doc:AddingTags>
- <doc:AddingComments>
- <doc:AssociatingBugs>
- <doc:BugIdentifiers>
- ``Tag()``
- ``Trait/bug(_:_:)``
- ``Trait/bug(_:id:_:)-10yf5``
- ``Trait/bug(_:id:_:)-3vtpl``

### 处理问题

- ``Trait/compactMapIssues(_:)``
- ``Trait/filterIssues(_:)``

### 创建自定义 trait

- ``Trait``
- ``TestTrait``
- ``SuiteTrait``
- ``TestScoping``

### 支持类型

- ``Bug``
- ``Comment``
- ``ConditionTrait``
- ``IssueHandlingTrait``
- ``ParallelizationTrait``
- ``Tag``
- ``Tag/List``
- ``TimeLimitTrait``

# ``Trait``

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

## Topics

### 启用和禁用测试

- ``Trait/enabled(if:_:sourceLocation:)``
- ``Trait/enabled(_:sourceLocation:_:)``
- ``Trait/disabled(_:sourceLocation:)``
- ``Trait/disabled(if:_:sourceLocation:)``
- ``Trait/disabled(_:sourceLocation:_:)``

### 控制测试的运行方式

- ``Trait/timeLimit(_:)-4kzjp``
- ``Trait/serialized``
 
### 对测试进行分类并添加信息

- ``Trait/tags(_:)``
- ``Trait/comments``

### 关联 bug

- ``Trait/bug(_:_:)``
- ``Trait/bug(_:id:_:)-10yf5``
- ``Trait/bug(_:id:_:)-3vtpl``

### 在测试或套件前后运行代码

- ``TestScoping``
- ``Trait/scopeProvider(for:testCase:)-cjmg``
- ``Trait/TestScopeProvider``
- ``Trait/prepare(for:)-3s3zo``

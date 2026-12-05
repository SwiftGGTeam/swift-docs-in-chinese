# 限制测试的运行时间

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023-2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

为测试设置运行时长的上限，超出后即判定为失败。

## 概述

有些测试本身就可能运行得很慢：它们可能需要大量系统资源才能完成，可能依赖从服务器下载的数据，或者可能以其他方式依赖于外部因素。

如果某个测试可能会无限期地停滞，或者可能会消耗过多的系统资源而无法有效完成，可以考虑为它设置一个时间限制，这样当它运行时间过长时就会被标记为失败。使用 ``Trait/timeLimit(_:)-4kzjp`` trait 作为上限：

```swift
@Test(.timeLimit(.minutes(60))
func serve100CustomersInOneHour() async {
  for _ in 0 ..< 100 {
    let customer = await Customer.next()
    await customer.order()
    ...
  }
}
```

如果上面的测试函数执行时间超过一小时（60 x 60 秒），它所运行的任务就会被[取消](https://developer.apple.com/documentation/swift/task/cancel())，并且该测试会以类型为 ``Issue/Kind-swift.enum/timeLimitExceeded(timeLimitComponents:)`` 的问题而失败。

- Note: 如果有多个时间限制 trait 应用于同一个测试，测试库会使用其中最短的时间限制。

出于性能考虑，或为了确保测试有足够的运行时间，测试库可能会调整指定的时间限制。具体来说，测试会被应用一个（默认）以一分钟为单位的粒度。测试库还可以配置每个测试的最大时间限制，该限制会覆盖所应用的任何时间限制 trait。

### 为测试套件应用时间限制

当你为测试套件应用时间限制时，测试库会将其递归地应用到该套件中的所有测试函数和子测试套件上。该时间限制适用于测试套件及其所有子测试套件中的每个测试，对于参数化测试，则适用于每个测试用例。

例如，如果一个套件包含五个测试，而你应用了一个时长为一分钟的时间限制 trait，那么该套件中的每个测试最多都可以运行一分钟。

### 为参数化测试应用时间限制

当你为参数化测试函数应用时间限制时，测试库会将其*分别*应用到每次调用上，这样如果只有部分用例因超时而失败，测试库就不会错误地将成功的用例标记为失败。

# 串行或并行运行测试

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

控制测试是串行运行还是并行运行。

## 概述

默认情况下，测试彼此并行运行。测试库借助任务组来实现并行化，并且所有测试通常运行在同一个进程中。同时运行的测试数量由 Swift 运行时控制。

<!-- TODO: discuss .serialized(for:) -->

## 禁用并行化

可以使用 ``Trait/serialized`` trait 按函数或按套件禁用并行化：

```swift
@Test(.serialized, arguments: Food.allCases) func prepare(food: Food) {
  // This function will be invoked serially, once per food, because it has the
  // .serialized trait.
}

@Suite(.serialized) struct FoodTruckTests {
  @Test(arguments: Condiment.allCases) func refill(condiment: Condiment) {
    // This function will be invoked serially, once per condiment, because the
    // containing suite has the .serialized trait.
  }

  @Test func startEngine() async throws {
    // This function will not run while refill(condiment:) is running. One test
    // must end before the other will start.
  }
}
```

当这个 trait 添加到参数化测试函数上时，它会让该测试串行而非并行地运行其各个测试用例。当它应用到非参数化测试函数上时，不会产生任何效果。当它应用到测试套件上时，它会让该套件串行而非并行地运行其包含的测试函数和子套件。

这个 trait 是递归应用的：如果将它应用到某个套件上，那么该套件中包含的所有参数化测试或测试套件也都会被串行化（这些套件中包含的测试同样如此，依此类推）。

这个 trait 不会影响某个测试相对于其同级测试或无关测试的执行。如果全局禁用了测试并行化（例如，向 `swift test` 命令传递 `--no-parallel`），这个 trait 不会产生任何效果。

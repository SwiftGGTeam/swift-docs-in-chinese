# 模块不可测试（ModuleNotTestable）

## 概述

使用 `@testable import` 导入的模块必须使用 `-enable-testing` 编译器标志进行编译。

`@testable import` 让模块的客户端在编写测试时可以访问 `internal` API。如果被导入的模块没有使用 `-enable-testing` 编译器标志进行编译，`@testable import` 就会报错。建议只在调试构建或其他不用于生产环境的构建中使用 `-enable-testing`。

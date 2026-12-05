# 将 Swift 包管理器作为库使用

将 Swift 包管理器作为依赖引入你的 Swift 包。

## Overview

> Warning: **libSwiftPM API 是*不稳定*的，随时可能发生变化。**

Swift 包管理器采用基于库的架构，其顶层库产品名为 `libSwiftPM`。其他包可以将 SwiftPM 添加为包依赖，并在 `libSwiftPM` 之上创建强大的自定义构建工具。

`libSwiftPM` 中只包含数据模型（不含包管理器构建系统）的子集以 `libSwiftPMDataModel` 的形式提供。任何一个客户端都应只依赖其中之一，而不要同时依赖两者。

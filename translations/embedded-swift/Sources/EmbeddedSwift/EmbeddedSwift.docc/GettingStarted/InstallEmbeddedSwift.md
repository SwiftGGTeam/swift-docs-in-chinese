# 安装嵌入式 Swift

获取使用嵌入式 Swift 所需的工具。

## 概述

安装用于嵌入式开发的 Swift 的最佳方式是使用 [`swiftly`](http://github.com/swiftlang/swiftly)，它是官方的 Swift 工具链安装与管理工具。由于嵌入式 Swift 仍处于实验阶段，Swift 的公开发布版本尚不支持它，因此你需要使用开发版工具链。

关于如何安装 `swiftly`，请参阅[入门](https://www.swift.org/swiftly/documentation/swiftly/getting-started)指南。

> Note: Swiftly 会在执行 `swiftly init` 时安装最新的发布版工具链。如果你只打算使用嵌入式 Swift，可以使用 `swiftly init --skip-install` 选项来避免下载这个工具链。

安装 Swiftly 之后，运行以下命令，安装适用于你的平台的最新 main 分支“开发快照”（Development Snapshot）工具链：

```shell
$ swiftly install main-snapshot
...
main-snapshot-YYYY-MM-DD installed successfully!
```

要测试 Swift 是否已安装，请在 shell 或终端应用中运行 `swift --version`。输出中应当包含“6.2-dev”，这表示你安装的是“开发快照”工具链。

```shell
$ swift --version
Apple Swift version 6.2-dev (LLVM 81ab6d9f7e4810f, Swift 9cc1947527bacea)
Target: arm64-apple-macosx15.0
Build config: +assertions
```

> Warning: 在使用其他 shell（例如集成在 IDE 中的 shell）时，请注意确认其报告的 Swift 版本与你安装 Swift 时所用 shell 中的版本一致。

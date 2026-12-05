# 安装 Swift 工具链

使用 Swiftly 安装 Swift 工具链。

## 概述

使用 swiftly 安装 Swift 工具链，包括安全地下载工具链，并将其解压到你账户中一个约定的位置。本指南将带你了解安装 Swift 工具链的各种方式。请按照 <doc:getting-started> 指南安装 swiftly。

安装 Swift 工具链最简单的方式是选择最新的稳定发布版本：

```
$ swiftly install latest
```

> Note: 安装工具链之后，可能还需要某些系统依赖。Swiftly 会提供说明，告诉你还需要安装哪些额外的依赖。

如果这是唯一已安装的工具链，swiftly 会自动使用它。当你运行 `swift`（或其他工具链命令）时，就会使用这个已安装的版本。

```
$ swift --version

Swift version 5.8.1 (swift-5.8.1-RELEASE)
Target: x86_64-unknown-linux-gnu
```

你可以精确地指定要安装的发布版本。例如，以下命令会安装 5.6.1 版本的工具链：

```
$ swiftly install 5.6.1
```

安装了多个工具链之后，你可能会注意到 swift 使用的是你最先安装的版本，而不是最后安装的版本。Swiftly 允许你通过「使用（use）」工具链来快速切换工具链，swiftly 为此提供了一个子命令。

```
$ swiftly use 5.6.1
```

你可以在 `install` 子命令上使用 `--use` 开关，将 `install` 和 `use` 合并为一条命令：

```
$ swiftly install --use 5.7.1
```

有时你想要某个次版本（例如 5.7）最新可用的修订版本。如果你在请求的版本中省略修订版本号，swiftly 会安装最新的修订版本。

```
$ swiftly install 5.7
Installing Swift 5.7.2
```

Swiftly 支持安装开发快照工具链。例如，你可以使用「main-snapshot」选择器安装下一个主版本最新可用的快照，提前让你的代码为它的到来做好准备。

```
$ swiftly install main-snapshot
```

如果你正在排查某个特定快照上的问题，可以通过日期下载该快照。

```
$ swiftly install main-snapshot-2022-01-28
```

同样的快照功能也适用于版本快照，既可以安装最新可用的版本快照，也可以安装特定日期的版本快照。

```
$ swiftly install 5.7-snapshot
$ swiftly install 5.7-snapshot-2022-08-30
```



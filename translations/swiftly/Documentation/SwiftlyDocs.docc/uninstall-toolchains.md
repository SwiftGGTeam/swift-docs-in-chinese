# 卸载 Swift 工具链

移除不再需要的 Swift 工具链。

## 概述

安装了多个工具链之后，可用工具链的列表可能会变得难以管理，而且每个工具链都可能占用大量存储空间。本指南介绍如何卸载那些通过 swiftly 安装、但已不再需要的工具链。

如果你想卸载某个发布版本，请给出完整的三段式版本号（主版本号、次版本号和修订版本号）：

```
$ swiftly uninstall 5.6.1
```

当你不再需要某个 Swift 次版本的所有修订版本时，可以省略修订版本号，将它们全部移除。

```
$ swiftly uninstall 5.6
```

快照可以通过版本（或 main）加日期的方式逐个移除。

```
$ swiftly uninstall main-snapshot-2022-08-30
$ swiftly uninstall 5.7-snapshot-2022-08-30
```

逐个移除已安装的所有快照可能会很耗时。你可以用一条命令移除所有 main 快照或某个版本的所有快照。

```
$ swiftly uninstall main-snapshot
$ swiftly uninstall 5.7-snapshot
```

你可以使用 list 子命令查看剩余的已安装工具链：

```
$ swiftly list

Installed release toolchains
----------------------------
Swift 5.10.1 (in use)

Installed snapshot toolchains
-----------------------------
```

至此，你已经了解了如何借助 swiftly 以不同方式卸载工具链，以便管理你的开发环境。

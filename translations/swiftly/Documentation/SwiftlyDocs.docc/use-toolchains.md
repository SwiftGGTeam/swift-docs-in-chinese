# 使用 Swift 工具链

选择一个已安装的工具链作为默认工具链。

## 概述

Swiftly 工具链包含各种编译器、链接器、调试器、文档生成器，以及其他用于 Swift 开发的实用工具。使用某个工具链会激活它，这样当你运行工具链命令时，就会使用该版本来运行。

安装工具链后，你可以立即开始使用它。如果你没有安装其他工具链，它就会成为默认工具链。

```
$ swiftly install latest
$ swift --version
Swift version 6.0.3 (swift-6.0.3-RELEASE)
Target: aarch64-unknown-linux-gnu
$ swift build    # Build with the current toolchain
```

当你安装了多个工具链时，可以使用 `swiftly use` 命令选择要使用哪一个。下面的示例演示了安装两个工具链并显式使用其中一个：

```
$ swiftly install 5.10.1
$ swiftly install main-snapshot
$ swiftly use 5.10.1
$ swift build    # Builds with the 5.10.1 toolchain
$ swift test     # Tests with the 5.10.1 toolchain
$ swiftly use main-snapshot
$ swift build    # Builds with the latest snapshot toolchain on the main branch
$ lldb           # Run the debugger from the latest snapshot toolchain
```

`use` 命令不要求提供完整的版本号。只提供主版本号，或者提供主版本号和次版本号就足够了。Swiftly 会使用你已安装的、与之匹配的最新版本（如果有的话）。

```
$ swiftly use 5
swift --version  # Version matches the 5.10.1 toolchain that was installed above
```

如果你不确定正在使用的是哪个工具链，可以执行 `swiftly use` 命令查看详细信息：

```
$ swiftly use
Swift 5.10.1 (default)
```

你可以使用 `--print-location` 标志打印工具链的确切位置：

```
$ swiftly use --print-location
/Users/someuser/Library/Developer/Toolchains/swift-5.10.1-RELEASE.xctoolchain
```

## 共享推荐的工具链版本

Swiftly 可以在你的 git 仓库顶层创建并更新一个特殊的 `.swift-version` 文件，这样你就可以与团队其他成员共享你的工具链偏好：

```
$ cd path/to/git/repository
$ swiftly use 6.0.1
A new file `path/to/git/repository/.swift-version` will be created to set the new in-use toolchain for this project.
Alternatively, you can set your default globally with the `--global-default` flag. Proceed with creating this file? (Y/n) Y
$ cat .swift-version
6.0.1
```

当团队成员在这个 git 仓库中使用 swiftly 时，正在使用的工具链会与该文件中的版本一致。

```
$ cd path/to/git/repository
$ swift --version
Swift version 6.0.1 (swift-6.0.1-RELEASE)
Target: aarch64-unknown-linux-gnu
```

如果该团队成员的系统上没有安装这个工具链，就会出现错误。他们可以像这样自动安装所选的工具链：

```
$ cd path/to/git/repository
$ swiftly install    # Installs the version of the toolchain in the .swift-version file
```

如果你想为某一条命令临时使用某个工具链版本，可以尝试 `swiftly run`。下面的命令展示了使用 swiftly 以最新快照工具链构建你的包的示例：

```
$ swiftly run swift build +main-snapshot
```

> Note: 必须先在系统上安装该工具链，才能使用它运行命令。

如果你的工作目录（或其父目录）中存在 `.swift-version` 文件，Swiftly 会使用它来选择正在使用的工具链。如果你所在的目录中没有这个文件，你可以设置一个全局默认工具链，在这种情况下使用。

```
$ swiftly use --global-default 6.0.1
```

这里，`--global-default` 标志确保在没有 `.swift-version` 文件、并且 `swiftly run` 命令中也没有指定版本时，全局默认工具链被设置为「6.0.1」工具链。该标志不会尝试创建 `.swift-version` 文件，如果该文件已经存在，也不会更新它。

## 正在使用的工具链与默认工具链

当你列出已安装的工具链，或者使用 `swiftly use` 命令打印当前正在使用的工具链时，会同时出现「in use」（正在使用）和「default」（默认）两种标签。有时同一个工具链会同时带有这两个标签！

```
$ swiftly list
Installed release toolchains
----------------------------
Swift 6.0.3
Swift 6.0.2 (in use) (default)

Installed snapshot toolchains
-----------------------------
```

被标记为「in use」的工具链，就是从当前工作目录运行工具链命令时将会使用的工具链。选中哪个工具链，取决于 `.swift-version` 文件中的内容；如果该位置没有这样的文件，则取决于全局默认设置。

default 标签用于表示全局默认工具链，它与任何 Swift 版本文件无关。全局默认工具链用于该文件不存在的情况，在这些情况下，它决定了正在使用的工具链。

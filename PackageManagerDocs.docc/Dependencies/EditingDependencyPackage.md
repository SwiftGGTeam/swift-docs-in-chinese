# 编辑 Swift 包所使用的远程依赖

临时将远程依赖切换为本地依赖，以便编辑该依赖。

## 概述

当你的工作需要修改某个依赖时（例如修复 bug 或添加新 API），Swift 包管理器支持编辑依赖。包管理器会将该依赖移动到 `Packages/` 目录下的某个位置，你可以在那里编辑它。

对于处于可编辑状态的包，`swift build` 会直接使用该目录中的源代码进行构建，而不管它们的状态、Git 仓库状态、标签或依赖解析所需的标签如何。换句话说，它*只是*基于现有的源代码进行构建。当存在可编辑的包时，依赖图中该包的所有实例都会使用它。你可以不受限制地编辑依赖图中的全部、部分包，或者不编辑任何包。

可编辑的包最适合用来对依赖代码进行试验，或者创建补丁并提交到依赖所有者的仓库（上游）。使用 <doc:PackageEdit> 可以通过两种方式将包置于可编辑状态。第一个示例从当前已解析的版本创建一个名为 `bugFix` 的分支，并将依赖 `PlayingCard` 放入 `Packages/` 目录：

```bash
$ swift package edit PlayingCard --branch bugFix
```

第二种方式与之类似，不同之处在于包管理器会让该依赖停留在你指定的提交上，处于分离 HEAD（detached HEAD）状态。

```bash
$ swift package edit PlayingCard --revision 969c6a9
```

> Note: 如果没有提供分支或修订选项，包管理器会在分离 HEAD 状态下使用当前已解析的版本。

包进入可编辑状态后，你可以进入目录 `Packages/PlayingCard` 进行修改、构建，然后推送修改或向上游仓库发起拉取请求（pull request）。

你可以使用 <doc:PackageUnedit> 结束对包的编辑。


```bash
$ swift package unedit PlayingCard
```

这会将被编辑的依赖从 `Packages/` 中移除，并恢复原先解析的版本。

如果你有未提交的修改，或者有尚未推送到远程仓库的修改，这个命令会失败。如果你想丢弃这些修改并结束编辑，请使用 `--force` 选项：

```bash
$ swift package unedit PlayingCard --force
```

### 基于最新代码开发

这个功能允许你使用文件系统上的本地检出（checkout）来覆盖某个依赖。这个检出完全不受包管理器管理，会被原样使用。唯一的要求是，被覆盖的检出中的包名称不应改变。当你同时开发多个包，或者在开发应用的同时开发包时，这个功能非常有用。

关联（或创建）本地检出的命令是：

```bash
$ swift package edit <package name> \
    --path <path/to/dependency>
```

例如，如果 `PlayingCard` 依赖 `swift-collections`，而你在 `/workspace/swift-collections` 有一个 `swift-collections` 的检出：

```bash
$ swift package edit swift-collections \
    --path /workspace/swift-collections
```

如果你指定的路径下不存在 `swift-collections` 的检出，则会创建一个。如果检出已存在，包管理器会验证给定路径下的包名称并关联到它。

包管理器还会在 `Packages/` 目录中创建一个指向该检出路径的符号链接。

使用 <doc:PackageUnedit> 命令停止使用本地检出：

```bash
$ swift package unedit swift-collections
```

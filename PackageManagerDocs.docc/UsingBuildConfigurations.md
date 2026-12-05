# 使用构建配置

控制 app 或包的构建配置。

## 概述

包管理器支持两种常规的构建配置：Debug（默认）和 Release。

### Debug

默认情况下，运行 `swift build` 会使用包的 debug 配置进行构建。你也可以使用 `swift build -c debug`。包管理器会将构建产物放在 `.build` 文件夹下名为 `debug` 的目录中。在 debug 配置下构建时，Swift target 会使用以下 Swift 编译器标志：

* `-Onone`：不进行任何优化地编译。
* `-g`：生成调试信息。
* `-enable-testing`：启用 Swift 编译器的可测试性功能。

debug 配置下的 C 语言 target 使用以下标志：

* `-O0`：不进行任何优化地编译。
* `-g`：生成调试信息。

### Release

要以 release 模式构建，请输入 `swift build -c release`。包管理器会将构建产物放在 `.build` 文件夹下名为 `release` 的目录中。在 release 配置下构建时，Swift target 会使用以下 Swift 编译器标志：

* `-O`：启用优化进行编译。
* `-whole-module-optimization`：（按模块）将输入文件放在一起优化，而不是逐个单独优化。

release 配置下的 C 语言 target 使用以下标志：

* `-O2`：启用优化进行编译。

### 额外的标志

你可以通过三种不同的方式向 C、C++ 或 Swift 编译器传递额外的标志：

* 传递给这些工具的命令行标志：`-Xcc`（用于 C 编译器）或 `-Xswiftc`（用于 Swift 编译器）等标志会为清单中的所有 target 传递相应的标志。

* 清单中特定于 target 的标志：使用 `cSettings` 或 `swiftSettings` 等选项，对特定 target 的编译标志进行细粒度控制。

* 目标 JSON 文件：当你有了一组适用于所有 target 的可用命令行标志后，可以将它们收集到一个 JSON 文件中，并通过 `extra-cc-flags` 和 `extra-swiftc-flags`，配合 `--destination example.json` 传入。

其中一个区别是：为方便起见，通过 `-Xcc` 命令行或清单的 `cSettings` 传递的 C 标志也会提供给 Swift 编译器工具，而 `extra-cc-flags` 则不会。

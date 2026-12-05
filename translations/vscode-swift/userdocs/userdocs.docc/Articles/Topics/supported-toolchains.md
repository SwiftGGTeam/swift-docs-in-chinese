# 支持的工具链

了解本扩展支持哪些 Swift 版本。

## 概述

Swift 扩展支持以下 Swift 工具链：
 * 5.9
 * 5.10
 * 6.0
 * 6.1
 * 6.2

本扩展也力求能与基于 main 分支构建的最新 nightly 工具链配合使用。

Swift 扩展的某些功能仅适用于较新版本的工具链。我们建议使用最新版本的 Swift 工具链，以便充分发挥本扩展的作用。以下功能仅适用于下表所列的特定工具链：

功能                       | 最低工具链要求
-------------------------- | ------------------------------------- 
使用 `lldb-dap` 调试       | 6.0
<doc:docc-live-preview>    | 6.2

## 工具链管理

Swift 扩展会自动检测你的环境中安装的 Swift 工具链。它会查找 `PATH` 中可用的 `swift` 二进制文件；如果找不到，就会提示你[从 Swift.org 安装工具链](https://swift.swiftgg.team/install)。

<div class="warning" markdown="1">
如果你在 VS Code 打开期间安装了工具链或 Swiftly，很可能需要完全退出 VS Code 后再重新打开。这样可以确保扩展宿主获得更新后的 PATH，让扩展能够找到工具链。
</div>

如果你的系统上安装了多个 Swift 工具链，可以使用 `Swift: Select Toolchain...` 命令告诉扩展要使用哪个工具链。该命令会列出 VS Code 在你系统上找到的所有工具链，并让你在它们之间切换。

@Video(
    source: "toolchain-selection.mp4",
    alt: "A video showing a VS Code window. The command palette is opened to run the 'Swift: Select Toolchain...' command which is then used to select Xcode as the preferred toolchain.",
    poster: "toolchain-selection.png"
)

## Swiftly 支持

本扩展支持由 [swiftly](https://github.com/swiftlang/swiftly) 管理的工具链。swiftly 是 Swift 工具链的安装和管理工具，也是在 macOS 和 Linux 上安装 Swift 工具链的推荐方式。关于安装 swiftly 的说明，请参阅 [Swift.org 上的安装说明](https://swift.swiftgg.team/install)。Swift.org 上还有一份 [swiftly 入门指南](https://www.swift.org/swiftly/documentation/swiftly/getting-started/)。

从 `> Swift: Select Toolchain...` 菜单中选择一个由 swiftly 管理的工具链来使用。

如果你在命令行中执行了 `swiftly use`，必须重启 VS Code 或执行 `> Developer: Reload Window`，VS Code 的 Swift 扩展才会开始使用新的工具链。

### 安装工具链

Swift 扩展可以借助 swiftly 替你安装工具链。这样你就可以直接在 VS Code 界面中发现、安装和配置 Swift 工具链，而无需使用命令行。

在使用工具链安装功能之前，请确保满足以下要求：

* **Swiftly 1.1.0 或更新版本**——安装功能需要 swiftly 1.1.0 或更新版本。在终端中运行 **`swiftly self-update`** 来获取最新版本的 swiftly。
* **管理员权限**——在 Linux 系统上，安装后可能需要 `sudo` 来为工具链安装系统依赖。

你可以通过 `Swift: Select Toolchain...` 命令访问安装命令，也可以直接运行以下命令：
- **`Swift: Install Swiftly Toolchain...`**——通过 swiftly 安装稳定版 Swift 工具链
- **`Swift: Install Swiftly Snapshot Toolchain...`**——通过 swiftly 安装快照版 Swift 工具链

### .swift-version 支持

Swiftly 可以使用包根目录下一个特殊的 `.swift-version` 文件，让你与团队其他成员共享你的工具链偏好。如果该文件存在，VS Code 的 Swift 扩展会遵从它，并使用其中指定的工具链来构建和测试你的包。

关于 `.swift-version` 文件的更多信息，请参阅 swiftly 关于[共享推荐的工具链版本](https://swiftpackageindex.com/swiftlang/swiftly/main/documentation/swiftlydocs/use-toolchains#Sharing-recommended-toolchain-versions)的文档。

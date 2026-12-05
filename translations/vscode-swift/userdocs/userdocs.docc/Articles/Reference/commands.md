# 命令

Swift 扩展添加的实用 VS Code 命令。


## 概述

Swift 扩展添加了以下命令，它们在命令面板中都带有 `"Swift: "` 前缀。

#### 配置

- **`Create New Project...`**——使用模板创建一个新的 Swift 项目。这会打开一个对话框，引导你创建新的项目结构。
- **`Create New Swift File...`**——在当前工作区中创建一个新的 `.swift` 文件。
- **`Select Toolchain...`**——选择你想使用其中 Swift 工具的本地已安装 Swift 工具链（在 macOS 上包括 Xcode 工具链）。
- **`Install Swiftly Toolchain...`**——使用 Swiftly 安装 Swift 工具链。显示可下载安装的 Swift 稳定版本列表。需要先安装 Swiftly。
- **`Install Swiftly Snapshot Toolchain...`**——使用 Swiftly 安装 Swift 快照工具链。显示可下载安装的开发快照列表。需要先安装 Swiftly。
- **`Generate SourceKit-LSP Configuration`**——为所选项目生成 `.sourcekit-lsp/config.json` 文件。生成的配置文件会预先填入与当前所用 Swift 工具链版本对应的 JSON schema。使用 `swift.sourcekit-lsp.configurationBranch` 设置可以固定该 schema 所来自的 SourceKit-LSP 分支。

以下命令仅在 macOS 上可用：

- **`Select Target Platform...`**——Swift 6.1 中提供的一个实验性命令，为 iOS、tvOS、watchOS 和 visionOS 项目提供代码补全。

#### 构建和调试

- **`Run Build`**——为当前打开文件所属的包运行 `swift build`。
- **`Debug Build`**——为当前打开文件所属的包运行启用了调试的 `swift build`，启动二进制文件并附加调试器。
- **`Attach to Process...`**——将调试器附加到一个已在运行的进程上进行调试。
- **`Clean Build Folder`**——清理当前打开文件所属包的 `.build` 文件夹，移除之前构建的所有产品。
- **`Generate Launch Configurations`**——生成 `swift` 调试启动配置，并将其持久保存到项目的 launch.json 文件中。当 `swift.autoGenerateLaunchConfigurations` 设置被禁用时，这很有用。

#### 依赖管理

- **`Resolve Package Dependencies`**——对当前打开文件所属的包运行 `swift package resolve`。
- **`Update Package Dependencies`**——对当前打开文件所属的包运行 `swift package update`。
- **`Reset Package Dependencies`**——对当前打开文件所属的包运行 `swift package reset`。
- **`Add to Workspace`**——将当前包添加到 VS Code 中的活动工作区。
- **`Clean Build`**——对当前打开文件所属的包运行 `swift package clean`。
- **`Open Package.swift`**——打开当前打开文件所属包的 `Package.swift`。
- **`Use Local Version`**——将包依赖切换为使用该包的本地版本，而不是远程仓库版本。
- **`Edit Locally`**——使包依赖可在本地编辑，让对该依赖的修改立即生效。
- **`Revert To Original Version`**——在做过本地修改后，将包依赖恢复为其原始的、未经编辑的状态。
- **`View Repository`**——在浏览器中打开所选 Swift 包的外部仓库。

#### 测试

- **`Test: Run All Tests`**——运行当前打开项目中所有测试 target 里的全部测试。
- **`Test: Rerun Last Run`**——重复上一次测试运行。
- **`Test: Open Coverage`**——打开最近一次生成的覆盖率报告（如果存在）。
- **`Test: Run All Tests in Parallel`**——并行运行所有测试。此操作只影响 XCTest 测试。Swift Testing 测试默认就是并行的，其并行性[在代码中控制](https://developer.apple.com/documentation/testing/parallelization)。

#### 代码片段和脚本

- **`Insert Function Comment`**——在当前文件中插入一个标准注释块，用于为 Swift 函数编写文档。
- **`Run Swift Script`**——将当前打开的文件作为 Swift 脚本运行。该文件不能属于任何构建 target。如果文件尚未保存，会先将其保存到一个临时文件中，以便运行。
- **`Run Swift Snippet`**——如果当前打开的文件是一个 Swift 代码片段，则运行它。
- **`Debug Swift Snippet`**——如果当前打开的文件是一个 Swift 代码片段，则调试它。

#### 诊断

- **`Capture Diagnostic Bundle`**——从 VS Code 中捕获一个诊断包，其中包含有助于排查 Swift 相关问题的日志和信息。
- **`Clear Diagnostics Collection`**——清除当前工作区中收集到的所有诊断信息，重新开始。
- **`Restart LSP Server`**——重启当前工作区的 Swift 语言服务器协议（LSP）服务器。
- **`Re-Index Project`**——强制重新索引项目，以刷新代码补全和符号导航支持。

> 💡 Tip: 可以从 VS Code 的命令面板访问这些命令，命令面板是所有 VS Code 扩展通用的。更深入的概述请参阅 [VS Code 关于命令面板的文档](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette)。

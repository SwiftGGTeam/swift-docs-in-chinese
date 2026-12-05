# 扩展设置

配置 Swift 扩展的行为。

## 概述

> 💡 Tip: 设置编辑器是所有 VS Code 扩展通用的。更深入的概述请参阅[关于个性化设置 VS Code 的文档](https://code.visualstudio.com/docs/getstarted/personalize-vscode)。

Swift 扩展提供了许多设置，你可以用它们来控制扩展的工作方式。扩展设置页面中提供了每项设置的详细说明。

本文档概述了一些实用的配置选项，这些选项在扩展设置页面的设置说明中没有涉及。

## 工作区设置

### 工作区文件夹中的多个包

如果你在 VS Code 中打开的工作区文件夹包含多个 Swift 包：
```
<workspace folder>
    /proj1
        /Package.swift
    /proj2
        /Package.swift
    /aSubfolder
        /proj3
            /Package.swift
```

你可以启用 `searchSubfoldersForPackages` 设置，让 Swift 扩展初始化所有这些项目。
```json
{
  "swift.searchSubfoldersForPackages": true,
}
```

此外，你还可以排除某些包，不对其进行初始化：
```json
{
  "swift.excludePathsFromActivation": {
    "**/proj2": true,
    "**/aSubfolder": true,
    "**/aSubfolder/proj3": false,
  },
}
```

### 多根工作区

除了打开[一个包含多个包的工作区文件夹](#工作区文件夹中的多个包)之外，VS Code 还有[多根工作区](https://code.visualstudio.com/docs/editing/workspaces/multi-root-workspaces)的概念，Swift 扩展也支持这种方式。

例如 myProj.code-workspace
```json
{
	"folders": [
		{
			"name": "proj1",
			"path": "./proj1"
		},
		{
			"name": "proj3",
			"path": "./aSubfolder/proj3"
		},
	],
	"settings": {
		"swift.autoGenerateLaunchConfigurations": false,
		"swift.debugger.debugAdapter": "lldb-dap",
    }
}
```

## 命令插件

Swift 包可以定义能执行任意任务的[命令插件](https://github.com/swiftlang/swift-package-manager/blob/main/Documentation/Plugins.md)。例如，[swift-format](https://github.com/swiftlang/swift-format) 包公开了一个 `format-source-code` 命令，它会使用 swift-format 来格式化某个文件夹中的源代码。在 VS Code 中可以使用 `> Swift: Run Command Plugin` 调用这些插件命令。

插件可能需要一些权限来执行任务，例如写入文件系统或使用网络。如果某个插件命令需要其中某项权限，集成终端中会提示你接受。如果你信任该命令，并希望在每次执行命令时都应用这些权限，可以在 `settings.json` 中配置 [`swift.pluginPermissions`](vscode://settings/swift.pluginPermissions) 设置。

```json
{
  "swift.pluginPermissions": {
    "PluginName:command": {
      "allowWritingToPackageDirectory": true,
      "allowWritingToDirectory": "/some/path/",
      "allowNetworkConnections": "all",
      "disableSandbox": true
    }
  }
}
```

键为 `PluginName:command` 时，会为特定命令设置权限。键为 `PluginName` 时，会为该插件中的所有命令设置权限。如果你希望对所有插件应用相同的权限，请使用 `*` 作为插件名称。优先级由具体程度决定，越具体的名称优先级越高。名称 `*` 最不具体，`PluginName:command` 最具体。

另外，你也可以在 tasks.json 中定义一个任务，并直接在该任务上定义权限。这会在 `> Swift: Run Command Plugin` 显示的列表中新增一个条目。

```json
{
  "type": "swift-plugin",
  "command": "command_plugin",
  "args": ["--foo"],
  "cwd": "command-plugin",
  "problemMatcher": ["$swiftc"],
  "label": "swift: command-plugin from tasks.json",

  "allowWritingToPackageDirectory": true,
  "allowWritingToDirectory": "/some/path/",
  "allowNetworkConnections": "all",
  "disableSandbox": true
}
```

如果你想为插件命令的调用提供特定的参数，可以使用 `swift.pluginArguments` 设置。为此设置定义一个数组，会将相同的参数应用于所有插件命令的调用。

```json
{
  "swift.pluginArguments": ["-c", "release"]
}
```

另外，你也可以使用 `PluginName:command` 指定这些参数应当应用于哪个具体命令。键为 `PluginName` 时，会对该插件中的所有命令使用这些参数。如果你希望所有插件都使用相同的参数，请使用 `*` 作为插件名称。

```json
{
  "swift.pluginArguments": {
    "PluginName:command": ["-c", "release"]
  }
}
```

## SourceKit-LSP

[SourceKit-LSP](https://github.com/apple/sourcekit-lsp) 是 Swift 扩展所使用的语言服务器，用于提供符号补全、跳转到定义等功能。它由 Apple 开发，为任何支持语言服务器协议（Language Server Protocol）的编辑器提供 Swift 和 C 语言支持。

### 后台索引

后台索引在 Swift 工具链 6.0 版本中作为实验性功能加入，随后在 6.1 中默认启用。有了这个功能，你无需先进行构建就能获得代码补全和诊断信息。

启动时，SourceKit-LSP 会从你的 `Package.swift` 中读取项目信息，并自动开始为项目建立索引。所有索引结果都缓存在工作区内的 `.build/index-build` 文件夹中。

你可以通过 [`swift.sourcekit-lsp.backgroundIndexing`](vscode://settings/swift.sourcekit-lsp.backgroundIndexing) 设置来启用或禁用此功能。

### 支持“Expand Macro”

如果你使用的是 nightly（`main`）工具链，可以启用对“Peek Macro”快速操作的支持。当光标位于宏上时，可以通过灯泡图标使用该操作。

要启用该支持，请在 settings.json 中设置以下 Sourcekit-LSP 服务器参数，或者在 [`swift.sourcekit-lsp.serverArguments`](vscode://settings/swift.sourcekit-lsp.serverArguments) 设置中添加两个新条目。

```json
"swift.sourcekit-lsp.serverArguments": [
  "--experimental-feature",
  "show-macro-expansions"
]
```

## Windows 开发

### 指定 Visual Studio 安装

在 Windows 上运行时，Swift 依赖许多开发者工具，包括 C++ 工具链和 Windows SDK。这些工具通常随 [Visual Studio](https://visualstudio.microsoft.com/) 一起安装。

如果你安装了多个版本的 Visual Studio，可以使用 [`swift.swiftEnvironmentVariables`](vscode://settings/swift.swiftEnvironmentVariables) 设置来设置 `VCToolsInstallDir` 环境变量，从而指定所需版本的路径。

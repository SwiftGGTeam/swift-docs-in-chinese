# 自动创建任务

为包的常用操作添加任务。

## 概述

对于包含 `Package.swift` 文件的工作区，Swift 扩展会添加以下任务：

- **Build All**：构建包中的所有 target。
- **Build Debug \<Executable\>**：Package.swift 中的每个可执行产品都会获得一个用于构建调试版本的任务。
- **Build Release \<Executable\>**：Package.swift 中的每个可执行产品都会获得一个用于构建发布版本的任务。
- **Clean Build Folder**：运行 `swift package clean`，移除所有构建产物。

> 💡 Tip: 任务使用的是所有 VS Code 扩展通用的工作流程。更多信息请参阅 [VS Code 关于任务的文档](https://code.visualstudio.com/docs/editor/tasks)。

在命令面板中，可以通过 **Terminal ▸ Run Task...** 和 **Terminal ▸ Run Build Task...** 命令使用这些任务。

## 为库 target 创建任务

默认情况下，只会为可执行产品自动创建构建任务。如果你把 `swift.createTasksForLibraryProducts` 设置为 true，就会创建额外的任务：
- **Build Debug \<Library\>**：Package.swift 中的每个库产品都会获得一个用于构建调试版本的任务。
- **Build Release \<Library\>**：Package.swift 中的每个库产品都会获得一个用于构建发布版本的任务。

> ⚠️ Important: 不会为自动库产品创建任务，因为构建时无法为自动产品指定 `--product` 选项。更多信息请参阅 [Swift 包管理器关于产品定义的文档](https://docs.swift.org/package-manager/PackageDescription/PackageDescription.html#product)。

## 组合任务

你可以在 `.vscode/tasks.json` 中把多个内置的 Swift 任务组合成一个[复合任务](https://code.visualstudio.com/docs/debugtest/tasks#_compound-tasks)。例如，你可以创建一个名为 `Clean Rebuild` 的复合任务，先运行 `swift: Clean Build Folder` 任务，再运行 `swift: Build All` 任务：

```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Clean Rebuild",
            "dependsOn": ["swift: Clean Build Folder", "swift: Build All"],
            "dependsOrder": "sequence",
            "group": "build"
        }
    ]
}
```

[VS Code 调试配置](https://code.visualstudio.com/docs/debugtest/debugging-configuration)有一个 `preLaunchTask` 属性，可以用来在启动调试器之前运行单个任务。你可以使用复合任务，把多个较小的任务作为一个 `preLaunchTask` 来运行。例如，如果你在 `.vscode/launch.json` 中添加以下内容，VS Code 会在启动调试器之前运行 `Clean Rebuild` 复合任务：

```json
{
    "configurations": [
        {
            "type": "swift",
            "request": "launch",
            "name": "Launch MyApp",
            "target": "MyApp",
            "preLaunchTask": "Clean Rebuild"
        }
    ]
}
```

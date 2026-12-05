# 调试

使用 LLDB 调试你的 Swift 可执行文件。

## 概述

当你打开一个 Swift 包（包含 `Package.swift` 文件的目录）时，本扩展会自动为包中的每个可执行文件生成构建任务和启动配置。此外，如果包中包含测试，扩展还会创建一个专门用于运行这些测试的配置。这些配置都使用 CodeLLDB 扩展作为调试器。

> 💡 Tip: 调试工作流程是所有 VS Code 扩展通用的。更深入的概述请参阅 [VS Code 关于测试的文档](https://code.visualstudio.com/docs/debugtest/testing)。
>
> 使用 6.0 或更高版本的 Swift 工具链时，调试效果最好。

使用 **Run > Start Debugging** 菜单项来运行可执行文件并开始调试。如果你有多个启动配置，可以在调试器视图中选择要使用哪个启动配置。

## 启动配置

Swift 扩展会自动为你所有的可执行产品生成启动配置。你可以通过工作区中的 `.vscode/launch.json` 文件来自定义这些配置，添加环境变量、参数等。

每个生成的启动配置的 `"type"` 都设置为 `"swift"`。swift 启动配置的属性与 [`lldb-dap` 提供的属性](https://marketplace.visualstudio.com/items?itemName=llvm-vs-code-extensions.lldb-dap)一致。你可以使用 VS Code 中的代码补全来帮助你向启动配置添加属性。

### 启动可执行文件

最基本的启动配置使用 `"launch"` 请求，并提供一个要调试的程序。例如：

```javascript
{
    "label": "Debug my-executable", // Human readable name for the configuration
    "type": "swift",                // All Swift launch configurations use the same type
    "request": "launch",            // Launch an executable
    "program": "${workspaceFolder}/.build/debug/my-executable"
}
```

`program` 属性支持 `${binPath}` 变量，它会解析为从构建目录到二进制输出目录的相对路径。这很有用，因为二进制文件的输出位置会因所使用的 Swift 构建系统而异（例如 `.build/debug` 与 `.build/out/Products/Debug`）：

```javascript
{
    "label": "Debug my-executable",
    "type": "swift",
    "request": "launch",
    "program": "${workspaceFolder}/.build/${binPath}/my-executable",
    "configuration": "debug"
}
```

对于基于 SwiftPM 的项目，你可以指定 `target` 和 `configuration` 来代替 `program`，这样你的调试配置就可以在不同平台上的不同开发者之间共享：

```javascript
{
    "label": "Debug my-executable", // Human readable name for the configuration
    "type": "swift",                // All Swift launch configurations use the same type
    "request": "launch",            // Launch an executable
    "target": "my-executable",
    "configuration": "debug"
}
```

你还可以指定许多其他选项来改变调试器的行为：

| 参数                          | 类型        | 描述                |
|-------------------------------|-------------|---------------------|
| program                       | string      | 要启动的可执行文件的路径。
| target                        | string      | 要启动的 target 的名称。仅在 SwiftPM 项目中可用。
| configuration                 | string      | 构建该 target 时使用的配置（debug 或 release）。仅在 SwiftPM 项目中可用。
| args                          | [string]    | 由命令行参数字符串组成的数组，会传递给被启动的程序。
| cwd                           | string      | 程序的工作目录。
| env                           | dictionary  | 启动程序时要设置的环境变量。对于有值的环境变量，每个环境变量字符串的格式为 "VAR=VALUE"；对于没有值的环境变量，格式仅为 "VAR"。
| stopOnEntry                   | boolean     | 是否在启动后立即停止程序。
| runInTerminal                 | boolean     | 在 IDE 的集成终端中启动程序。适用于调试交互式命令行程序。
| initCommands                  | [string]    | 调试器启动时执行的初始化命令。
| preRunCommands                | [string]    | 在程序启动前一刻执行的命令。
| postRunCommands               | [string]    | 程序成功启动后、处于停止状态且尚未自动继续运行之前，立即执行的命令。
| launchCommands                | [string]    | 代替启动进程而执行的自定义命令。在执行这些命令之前，会使用启动参数创建一个 target。这些命令可以选择创建一个新的 target，并且必须执行启动操作。这些命令完成后必须存在一个有效的进程，否则 \"launch\" 会失败。请使用 \"process launch -s\" 启动进程，使进程停在入口点，因为 lldb-dap 会在必要时自动恢复运行。
| stopCommands                  | [string]    | 每次程序停止时执行的命令。
| exitCommands                  | [string]    | 程序退出时执行的命令。
| terminateCommands             | [string]    | 调试会话结束时执行的命令。

### 附加到进程

你可以使用 `"attach"` 请求，并提供 `"program"` 或 `"pid"` 中的一个或两个，来附加到一个已有的进程：

```javascript
{
    "label": "Debug my-executable", // Human readable name for the configuration
    "type": "swift",                // All Swift launch configurations use the same type
    "request": "attach",            // Attach to a process
    "program": "${workspaceFolder}/.build/debug/my-executable",
    "pid": "${command:pickProcess}"
}
```

attach 请求的选项与 launch 请求大体相同，另外还有以下选项：

| 参数               | 类型        | 描述                |
|--------------------|-------------|---------------------|
| program            | string      | 要附加到的可执行文件的路径。此值是可选的，但有助于在附加到程序之前解析断点。
| pid                | number      | 你想要附加到的进程的进程 ID。如果省略 `pid`，调试器会尝试查找文件名与 `program` 中的文件名相匹配的进程，并附加到该程序。把此值设置为 `${command:pickMyProcess}` 可以在 IDE 中交互式地选择进程。
| waitFor            | boolean     | 等待进程启动。
| attachCommands     | [string]    | 在 `preRunCommands` 之后执行的 LLDB 命令，它们取代了通常执行附加操作的代码。这些命令可以创建一个新的 target，并以任意所需的方式附加或启动它。这使得自定义启动和附加配置成为可能。对于 core 文件，可以使用 `target create --core /path/to/core` 来附加。
# 编写命令插件

@Metadata {
    @Available("Swift", introduced: "5.6")
}

创建命令插件，提供扩展包管理器的命令。

## 概述

编写包插件的第一步是确定你需要哪种插件。

如果要提供用户可以随时执行、且与构建无关的操作，请实现命令插件。

> Note: 如果你的目标是生成应成为构建一部分的源文件，或者在每次构建开始时执行其他操作，请实现构建工具插件。有关创建构建工具插件的详细信息，请参阅 <doc:WritingBuildToolPlugin>。

命令插件由用户通过运行 `swift` `package` `<command>` `<arguments>` 随时调用。它们与构建图无关，通常以子进程的形式调用命令行工具来完成工作。

命令插件的声明方式与构建工具插件类似，只是它们声明的是 `.command()` 能力，并在插件脚本中实现不同的入口点。

命令插件会指定命令的语义意图——可能是某个预定义的意图，例如“文档生成”或“源代码格式化”，也可能是带有专门动词的自定义意图，该动词可以传给 `swift` `package` 命令。命令插件还可以指定它需要的任何特殊权限，例如修改包目录下文件的权限。

命令的意图声明提供了一种按功能类别对命令插件进行分组的方式，这样包管理器（或支持包管理器包的 IDE）就可以展示可用于特定用途的命令。例如，这种方式允许用不同的命令插件为包生成文档，同时仍然能够按意图对这些命令进行分组和发现。

插件可供定义它的包使用；如果存在对应的插件产品，那么任何直接依赖于该包的其他包也都可以使用它。

### 在包清单中声明命令插件

声明了命令插件的包，其清单可能如下所示：

```swift
import PackageDescription

let package = Package(
  name: "MyPluginPackage",
  products: [
    .plugin(
      name: "MyCommandPlugin",
      targets: [
        "MyCommandPlugin"
      ]
    )
  ],
  dependencies: [
    .package(
      url: "https://github.com/example/sometool",
      from: "0.1.0"
    )
  ],
  targets: [
    .plugin(
      name: "MyCommandPlugin",
      capability: .command(
        intent: .sourceCodeFormatting(),
        permissions: [
          .writeToPackageDirectory(reason: "This command reformats source files")
        ]
      ),
      dependencies: [
        .product(name: "SomeTool", package: "sometool"),
      ]
    )
  ]
)
```

在上面的示例中，插件声明了它的用途是源代码格式化，并且需要修改包目录中文件的权限。包管理器在沙盒中运行插件，沙盒会阻止网络访问和大部分文件系统访问。如果你声明了额外的权限，包管理器会在获得用户批准后授予这些权限，以允许网络访问或文件系统访问。

### 定义插件的工具依赖

当插件需要在 Swift 包管理器、IDE 和其他宿主环境中工作时，请将命令行工具声明为插件 target 的直接依赖。根据所声明的依赖，将可执行 target 的名称、可执行产品的名称或可执行 artifact 的名称传给 `PluginContext.tool(named:)`。可执行依赖会针对主机平台进行构建，二进制 artifact bundle 则必须提供一个支持主机平台的变体。

当包管理器从命令行调用命令插件、并且没有匹配的已声明依赖时，它会先搜索所选 Swift 编译器所在的目录，然后搜索调用进程的 `PATH` 中的目录。这种回退行为是包管理器命令行界面特有的；IDE 和其他宿主环境可能会提供不同的搜索目录。如果命令插件有意要求使用用户自行安装的工具，请在文档中说明这一要求，并在 `PluginContext.tool(named:)` 找不到该工具时报告清晰的诊断信息。

### 实现命令插件脚本

实现命令插件的源代码应放在包的 `Plugins` 子目录下。让插件的入口点遵循 `CommandPlugin` 协议：

```swift
import PackagePlugin
import Foundation

@main
struct MyCommandPlugin: CommandPlugin {
  func performCommand(
    context: PluginContext,
    arguments: [String]
  ) throws {
    // To invoke `sometool` to format code, start by locating it.
    let sometool = try context.tool(named: "sometool")

    // By convention, use a configuration file in the root 
    // directory of the package. This allows package owners to 
    // commit their format settings to their repository.
    let configFile = context
      .package
      .directory
      .appending(".sometoolconfig")

    // Extract the target arguments (if there are none, assume all).
    var argExtractor = ArgumentExtractor(arguments)
    let targetNames = argExtractor.extractOption(named: "target")
    let targets = targetNames.isEmpty
      ? context.package.targets
      : try context.package.targets(named: targetNames)

    // Iterate over the provided targets to format.
    for target in targets {
      // Skip any type of target that doesn't have 
      // source files.
      // Note: This could instead emit a warning or error.
      guard let target = target.sourceModule else { continue }

      // Invoke `sometool` on the target directory, passing 
      // a configuration file from the package directory.
      let sometoolExec = URL(fileURLWithPath: sometool.path.string)
      let sometoolArgs = [
        "--config",
        "\(configFile)",
        "--cache", 
        "\(context.pluginWorkDirectory.appending("cache-dir"))",
        "\(target.directory)"
      ]
      let process = try Process.run(sometoolExec, 
                                    arguments: sometoolArgs)
      process.waitUntilExit()

      // Check whether the subprocess invocation was successful.
      if process.terminationReason == .exit 
        && process.terminationStatus == 0
      {
        print("Formatted the source code in \(target.directory).")
      } else {
        let problem = "\(process.terminationReason):\(process.terminationStatus)"
        Diagnostics.error("Formatting invocation failed: \(problem)")
      }
    }
  }
}
```

构建工具插件应用于单个包 target，而命令插件不一定只作用于单个 target。`context` 参数提供了对输入的访问，其中包括一个精简版的包图，其根节点是应用该命令插件的包。

命令插件可以接受参数，你可以用这些参数控制插件操作的选项，或者进一步缩小插件的作用范围。这个示例沿用了传递 `--target` 的约定，将插件的作用范围限制在包中的一组 target 上。

插件只能使用标准系统库，不能使用来自其他包的库，例如 `SwiftArgumentParser`。因此，这个插件示例使用 *PackagePlugin* 模块中内置的 `ArgumentExtractor` 辅助工具来提取参数。

### 诊断

插件入口点都标记为 `throws`，从入口点抛出的任何错误都会导致这次插件调用被标记为失败。抛出的错误会呈现给用户，它应清楚地说明出了什么问题。

此外，插件可以使用 PackagePlugin 中的 `Diagnostics` API 发出警告和错误，这些警告和错误可以选择性地包含对文件路径以及这些文件中行号的引用。

### 调试与测试

包管理器目前没有专门支持调试和测试插件的功能。许多插件充当适配器，为调用执行实际工作的工具构造命令行。如果插件中包含较为复杂的代码，一个好办法是将这些代码提取到单独的源文件中，然后通过使用相对路径的符号链接将它们包含到单元测试中。

### Xcode 对 PackagePlugin API 的扩展

在 Apple 的 Xcode IDE 中调用插件时，插件可以访问 Xcode 提供的一个名为 *XcodeProjectPlugin* 的库模块。该模块扩展了 *PackagePlugin* API，让插件除了处理包之外，还可以处理 Xcode target。

要编写一个在任何环境中都能处理包、并且在 Xcode 中运行时还能有条件地处理 Xcode 项目的插件，插件应在 *XcodeProjectPlugin* 模块可用时有条件地导入它。例如：

```swift
import PackagePlugin

@main
struct MyCommandPlugin: CommandPlugin {
    /// This entry point is called when operating on a Swift package.
    func performCommand(context: PluginContext,
                        arguments: [String]) throws {
        debugPrint(context)
    }
}

#if canImport(XcodeProjectPlugin)
import XcodeProjectPlugin

extension MyCommandPlugin: XcodeCommandPlugin {
    /// This entry point is called when operating on an Xcode project.
    func performCommand(context: XcodePluginContext, 
                        arguments: [String]) throws {
        debugPrint(context)
    }
}
#endif
```

`XcodePluginContext` 输入结构体与 `PluginContext` 结构体类似，只是它提供的是对 Xcode 项目的访问。Xcode 项目的项目模型使用 Xcode 的命名和语义，与包管理器的有些不同。一些底层类型（例如 `FileList` 或 `Path`）在 `PackagePlugin` 和 `XcodeProjectPlugin` 中是相同的。

如果在 Xcode 用户界面中选择了某些 target，Xcode 会将它们的名称作为 `--target` 参数传给插件。

其他使用包管理器的 IDE 或自定义环境也可以类似地提供模块，用来定义新的入口点，并扩展核心 `PackagePlugin` API 的功能。

# 编写构建工具插件

@Metadata {
    @Available("Swift", introduced: "5.6")
}

创建构建工具来处理或生成文件。

## 概述

编写包插件的第一步是确定你需要哪种插件。如果要生成应成为构建一部分的源文件，或者要在每次构建开始时执行其他操作，请实现构建工具插件。构建工具插件会在包构建之前被调用，用于构造作为构建一部分运行的命令调用。

构建工具插件可以提供两种命令：

- term 预构建命令：包管理器在构建开始之前运行的命令。预构建命令可以生成任意数量的输出文件，这些文件的名称在运行命令之前无法预知。
- term 构建命令：包管理器会将这类命令纳入构建系统的依赖图，并根据其预先定义的输入和输出是否存在及其时间戳，在构建过程中的适当时机运行它们。

> Note: 如果你的目标是提供一个可以随时执行、且与构建无关的操作，请实现命令插件。有关创建命令插件的详细信息，请参阅 <doc:WritingCommandPlugin>。

对于预构建命令和构建命令，需要注意的是，构建工具插件本身并不执行工作，而是构造由构建在稍后运行的命令，真正执行工作的是这些命令。插件可以非常小，通常只负责为执行实际工作的构建命令组装命令行。

构建工具插件可供定义它的包使用；如果存在对应的插件产品，那么任何直接依赖于该包的其他包也都可以使用它。

### 构建命令

如果在命令运行之前就已经知道所有输入和输出的路径，应优先创建构建命令，而不是预构建命令。构建工具命令更高效，因为它们向构建系统提供了所需的信息，使构建系统能够高效地决定何时调用它们。

一个例子是源代码转换工具：它为每个输入文件生成一个（名称可预知的）输出文件。其他例子还包括构建命令无需先运行工具即可决定输出名称的情况。在这些情况下，构建系统只在某些预期输出缺失，或者输入自上次运行命令以来发生了变化时才会运行这些命令。构建命令不要求输入和输出一一对应；它可以通过检查输入 target，自由决定创建多少个输出文件（也可以不创建）。

### 预构建命令

只有在运行工具之前无法知道输出名称时，才创建预构建命令。如果决定输出文件数量和名称的是输入文件的*内容*（而不是输入文件的名称），就属于这种情况，例如根据配置文件的输入生成代码。构建系统会在每次构建之前运行预构建命令。因此，这些命令应自行做好缓存，尽量减少所需的工作，以免拖慢增量构建。

### 在包清单中声明构建工具插件

在包清单中声明构建工具插件。具体做法是在包的 `targets` 部分中使用 `pluginTarget` 条目。在 products 部分添加对应的 `plugin` 条目，即可让其他包使用该插件。

下面的示例定义了一个名为“MyBuildToolPlugin”的构建工具，它依赖于产品 `SomeTool`，并且可以被其他包使用：

```swift
import PackageDescription

let package = Package(
    name: "MyPluginPackage",
    products: [
        .plugin(
            name: "MyBuildToolPlugin",
            targets: [
                "MyBuildToolPlugin"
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
            name: "MyBuildToolPlugin",
            capability: .buildTool(),
            dependencies: [
                .product(name: "SomeTool", package: "sometool"),
            ]
        )
    ]
)
```

[插件 target](https://developer.apple.com/documentation/packagedescription/target/plugin(name:capability:dependencies:path:exclude:sources:)) 声明了插件的名称、能力及其依赖。`.buildTool()` 能力声明表示这里定义的是构建工具插件。该能力还指明了插件需要实现的入口点。

声明 `plugin` 产品后，依赖于该包的其他包就能看到这个插件。插件的名称不必与产品的名称相同，但为了避免混淆，它们通常是相同的。只列出该 target 提供的插件的名称。如果只在包内部使用构建工具插件，则无需声明 `plugin` 产品。

### 构建工具 target 的依赖

这些依赖指定了插件所构造的命令中可以使用的命令行工具。每个依赖可以是同一个包中的 `executableTarget` 或 `binaryTarget` target，也可以是另一个包中的 `executable` 产品。在上面的示例中，插件依赖于 *sometool* 包中假想的 *SomeTool* 产品，而定义该插件的包依赖于 *sometool* 包。注意，这并不一定意味着在调用插件时 *SomeTool* 已经构建完成。它的意思是，插件可以查找到该工具在插件所构造的命令运行时所在的路径。

可执行依赖会作为构建的一部分针对主机平台进行构建，而二进制依赖则是对包含预构建二进制文件的 `artifactbundle` 归档的引用（参见 [SE-305](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0305-swiftpm-binary-target-improvements.md)）。当工具使用与包管理器不同的构建系统构建，或者按需构建它的代价过高、需要特殊的构建环境时，通常会使用二进制 target。

根据所声明的依赖，将可执行 target 的名称、可执行产品的名称或可执行 artifact 的名称传给 `PluginContext.tool(named:)`。二进制 artifact bundle 必须包含一个支持主机平台的变体，因为即使包正在交叉编译，构建工具也是在主机上运行的。

声明依赖是让构建工具插件获得工具的可移植方式。Swift 包管理器还会搜索所选 Swift 编译器所在的目录，从而让当前工具链中的工具可用，但它不会为构建工具插件搜索用户的 `PATH`。IDE 和其他宿主环境可能会提供不同的搜索目录。不要要求用户把构建工具安装到 `PATH` 中，而应通过可执行依赖或二进制依赖来提供它。

### 实现构建工具插件脚本

默认情况下，Swift 包管理器会在 `Plugins` 目录下与插件 target 同名的子目录中查找已声明插件的实现。可以使用 target 声明中的 `path` 参数覆盖这一行为。

插件由一个或多个 Swift 源文件组成。让构建工具插件脚本的主入口点遵循 `BuildToolPlugin` 协议。

就像包清单导入包管理器提供的 *PackageDescription* 模块一样，包插件导入的是 *PackagePlugin* 模块。*PackagePlugin* 模块包含相应的 API，插件通过它从包管理器接收信息，并将结果传回给包管理器。插件脚本可以导入 *Foundation* 和其他标准库，但不能导入其他库。

下面的示例返回一个 `buildCommand` 实例，因此包管理器会将它纳入构建系统的命令图。如果任何输出文件缺失，或者任何输入文件的内容自上次运行该命令以来发生了变化，构建系统就会运行它。

```swift
import PackagePlugin

@main
struct MyPlugin: BuildToolPlugin {
    
  func createBuildCommands(context: PluginContext, 
                           target: Target) throws -> [Command] {
    // This plugin only runs for package targets that can have source files.
    guard let sourceFiles = target.sourceModule?.sourceFiles else { return [] }

    // Find the code generator tool to run (replace this with the actual one).
    let generatorTool = try context.tool(named: "my-code-generator")

    // Construct a build command for each source file with a particular suffix.
    return sourceFiles.map(\.url).compactMap {
        createBuildCommand(for: $0, in: context.pluginWorkDirectoryURL, with: generatorTool.url)
    }
  }

  func createBuildCommand(for inputPath: URL,
                          in outputDirectoryPath: URL,
                          with generatorToolPath: URL) -> Command? {
    // Skip any file that doesn't have the extension we're looking for
    // (replace this with the actual one).
    guard inputPath.pathExtension == "my-input-suffix" else { return .none }

    // Return a command that will run during the build to generate the output file.
    let inputName = inputPath.lastPathComponent
    let outputName = inputPath.deletingPathExtension().lastPathComponent + ".swift"
    let outputPath = outputDirectoryPath.appendingPathComponent(outputName)
    return .buildCommand(
        displayName: "Generating \(outputName) from \(inputName)",
        executable: generatorToolPath,
        arguments: ["\(inputPath)", "-o", "\(outputPath)"],
        inputFiles: [inputPath],
        outputFiles: [outputPath]
    )
  }
}
```

构建工具插件总是应用于某个 target，该 target 作为参数提供。只有源代码模块 target 才有源文件，因此遍历源文件的插件通常会检查所提供的 target 是否遵循 `SourceModuleTarget`。

构建工具插件也可以返回 `prebuildCommand` 类型的命令。这类命令在构建开始之前运行，可以向某个目录中写入输出文件，这些文件的名称在命令运行之前是未知的：

```swift
import PackagePlugin
import Foundation

@main
struct MyBuildToolPlugin: BuildToolPlugin {
    
  func createBuildCommands(context: PluginContext, 
                           target: Target) throws -> [Command] {

    // This example configures `sometool` to write to a 
    // "GeneratedFiles" directory in the plugin work directory 
    // (which is unique for each plugin and target).
    let outputDir = context.pluginWorkDirectoryURL
        .appendingPathComponent("GeneratedFiles")
    try FileManager.default.createDirectory(
        at: outputDir,
        withIntermediateDirectories: true)

    // Return a command to run `sometool` as a prebuild command. 
    // It runs before every build and generates source files 
    // into an output directory provided by the build context.
    return [.prebuildCommand(
            displayName: "Running SomeTool",
            executable: try context.tool(named: "SomeTool").path,
            arguments: [ "--verbose", "--outdir", outputDir ],
            outputFilesDirectory: outputDir)
    ]
  }
}
```

对于预构建命令，所有依赖都必须是二进制 target，因为这些命令在构建开始之前运行。

构建工具插件可以同时返回构建工具命令和预构建命令。插件运行后，构建系统会将插件提供的构建命令纳入构建图。这可能会带来一些变化，需要在后续构建中运行相应的命令。

构建系统会在插件运行之后、构建开始之前运行预构建命令。预构建命令所声明的 `outputFilesDirectory` 中的所有文件，都会被视为 target 中的源文件来处理。预构建命令应在该目录中添加或删除文件，以反映运行该命令的结果。

包管理器支持将生成的 Swift 源文件和资源作为输出，但不支持非 Swift 源文件。所有生成的资源都会按照在清单中使用 `.process()` 规则声明的方式进行处理。最终目标是支持所有可以作为源文件包含在 target 中的文件类型，并让插件能够更好地控制对生成文件的后续处理。

### 诊断

插件入口点都标记为 `throws`，从入口点抛出的任何错误都会导致构建系统将这次插件调用标记为失败。包管理器会将抛出的错误呈现给用户，该错误应清楚地说明出了什么问题。

此外，插件可以使用 PackagePlugin 中的 `Diagnostics` API 发出警告和错误。这些警告和错误可以选择性地包含对文件路径以及这些文件中行号的引用。

### 调试与测试

包管理器目前没有专门支持调试和测试插件的功能。许多插件充当适配器，为调用执行实际工作的工具构造命令行。如果插件中包含较为复杂的代码，一个好办法是将这些代码提取到单独的源文件中，然后通过使用相对路径的符号链接将它们包含到单元测试中。

### Xcode 对 PackagePlugin API 的扩展

在 Apple 的 Xcode IDE 中调用插件时，插件可以访问 Xcode 提供的一个名为 *XcodeProjectPlugin* 的库模块。该模块扩展了 *PackagePlugin* API，让插件除了处理包之外，还可以处理 Xcode target。

要编写一个在任何环境中都能处理包、并且在 Xcode 中运行时还能有条件地处理 Xcode 项目的插件，插件应在 *XcodeProjectPlugin* 模块可用时有条件地导入它。例如：

```swift
#if canImport(XcodeProjectPlugin)
import XcodeProjectPlugin

extension MyCommandPlugin: XcodeCommandPlugin {

  // Entry point for creating build commands for targets in Xcode projects.
  func createBuildCommands(context: XcodePluginContext,
                           target: XcodeTarget) throws -> [Command] {
    // Find the code generator tool to run (replace this with the actual one).
    let generatorTool = try context.tool(named: "my-code-generator")

    // Construct a build command for each source file with a particular suffix.
    return target.inputFiles.map(\.url).compactMap {
        createBuildCommand(for: $0,
                           in: context.pluginWorkDirectoryURL,
                           with: generatorTool.url)
    }
  }
}
#endif
```

`XcodePluginContext` 输入结构体与 `PluginContext` 结构体类似，只是它提供的是对 Xcode 项目的访问。Xcode 项目的项目模型使用 Xcode 的命名和语义，与包管理器的有些不同。一些底层类型（例如 `FileList` 或 `Path`）在 `PackagePlugin` 和 `XcodeProjectPlugin` 中是相同的。

如果在 Xcode 用户界面中选择了某些 target，Xcode 会将它们的名称作为 `--target` 参数传给插件。

其他使用包管理器的 IDE 或自定义环境也可以类似地提供模块，用来定义新的入口点，并扩展核心 `PackagePlugin` API 的功能。

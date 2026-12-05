# 为 Swift 框架或包编写文档

根据源代码中的注释创建开发者文档，添加带有代码片段的文章，并添加教程来提供引导式的学习体验。

## 概述

DocC（即 *Documentation Compiler*，文档编译器）让你可以轻松地为 Swift 框架和包制作内容丰富、引人入胜的开发者文档。该编译器将源代码中的注释与扩展文件、文章及其他资源结合起来构建文档，让你能够为开发者创建内容丰富、引人入胜的文档。

借助 DocC，你可以同时提供参考内容和概念内容，并使用强大的组织和链接功能将它们连接在一起。由于你直接在源代码中编写文档，因此可以使用你已经熟悉的工具（比如 Git）来跟踪变更。

### 根据源代码注释构建简单的文档

为了让 DocC 编译你的文档，Swift 编译器首先会构建你的 Swift 框架或包，并在编译产物旁边存储有关其公开 API 的额外信息。DocC 会使用这些信息，将文档编译成一个 DocC 归档。对于你的 target 所依赖的每一个 Swift 框架或包，都会重复这一过程。

![一张示意图，展示 Swift 编译器如何将代码转换为 Swift 框架，并将有关该框架公开 API 的信息提供给文档编译器，文档编译器再利用这些信息生成 DocC 归档。](docc-compilation-default)

要为你的 Swift 框架或包构建文档，请在预览模式下使用 DocC 命令行界面并指定一个位置。在 macOS 上，DocC 会监视该位置中的文件，并在你做出更改时重新编译。在其他平台上，你需要退出并重新启动 DocC 才能重新编译文档。

![Sloth 结构体文档渲染后的屏幕截图。](1_sloth)

> Tip: 你也可以使用 Swift-DocC 插件来[为 Swift 包构建文档归档][plugin-docs]。

[plugin-docs]: https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/generating-documentation-for-hosting-online/

DocC 会使用你在源代码中编写的注释作为其生成的文档页面的内容。至少要为框架的公开符号添加基本的文档注释，这样 DocC 就可以将这些信息用作符号的单句摘要。

你也可以添加详尽的文档注释来提供更多细节，包括有关参数、返回值和错误的信息。有关更多信息，请参阅 <doc:writing-symbol-documentation-in-your-source-files>。

### 配置更丰富的文档体验

默认情况下，DocC 只编译源代码中的符号文档，然后按符号的种类（比如协议、类、枚举等）将它们分组。当你想提供额外的内容或自定义符号的组织方式时，请使用文档目录（扩展名为“.docc”的目录）。

DocC 会将来自 Swift 编译器的公开 API 信息与文档目录的内容结合起来，生成内容丰富得多的 DocC 归档。

![一张示意图，展示 Swift 编译器如何将代码转换为 Swift 框架，并将有关该框架公开 API 的信息提供给文档编译器，文档编译器再将这些信息与文档目录结合起来，生成内容丰富的 DocC 归档。](docc-compilation-catalog)

当你想加入以下任何内容时，请使用文档目录：

* 介绍框架并排列其顶层符号的着陆页，以及为符号的属性和方法提供自定义组织方式的扩展文件。有关更多信息，请参阅 <doc:adding-structure-to-your-documentation-pages>。
* 补充源代码注释的扩展文件，以及提供辅助性概念内容的文章。有关更多信息，请参阅 <doc:adding-supplemental-content-to-a-documentation-catalog>。
* 通过分步讲解的交互式内容向开发者讲授 API 的教程。有关更多信息，请参阅 <doc:building-an-interactive-tutorial>。
* 文档中使用的资源文件，比如图片和视频。

> Important: 要在 Swift 包中使用文档目录，请确保清单的 Swift 工具版本设置为 `5.5` 或更高版本。

要将文档目录与包中的某个 target 关联起来，请将该目录添加到与该 target 的其他源文件相同的目录中（默认为 `[PackageRoot]/Sources/[TargetName]`）。

## 使用 DocC 插件构建、发布和预览文档

为 Swift 包构建文档的首选方式是使用 Swift-DocC 插件。请参阅该插件[文档](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/)中的说明，开始[构建](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/generating-documentation-for-a-specific-target)、[预览](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/previewing-documentation)文档，并将文档发布到你的[网站](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/generating-documentation-for-hosting-online)或 [GitHub Pages](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/publishing-to-github-pages)。

你也可以使用 DocC 命令行界面，详见 <doc:distributing-documentation-to-other-developers>。

## See Also

- <doc:writing-symbol-documentation-in-your-source-files>

<!-- Copyright (c) 2021-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->

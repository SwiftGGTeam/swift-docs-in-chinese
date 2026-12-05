# 语言功能

借助语言功能，更轻松地浏览和编写 Swift 代码。

## 概述

Swift 扩展通过 [SourceKit-LSP](https://github.com/apple/sourcekit-lsp) 提供代码补全、跳转到定义等语言功能。

> ⚠️ Important: 使用 6.1 之前的 Swift 工具链时，你需要至少构建一次项目，SourceKit-LSP 才能正常工作。每当你向项目添加新的依赖时，请务必重新构建项目，以便 SourceKit-LSP 更新其信息。

在 Swift 工具链 6.1 中，SourceKit-LSP 提供后台索引功能，会在启动时自动为你的项目建立索引。所有索引结果都缓存在工作区内的 `.build/index-build` 文件夹中。

语言功能是所有 VS Code 扩展共有的。更深入的概述请参阅 [VS Code 关于代码导航的文档](https://code.visualstudio.com/docs/editing/editingevolved)。

可以通过扩展设置来配置 SourceKit-LSP。更多信息请参阅 <doc:settings>。

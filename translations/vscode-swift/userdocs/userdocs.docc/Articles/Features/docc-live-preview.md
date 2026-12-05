# 文档实时预览

@Metadata {
    @Available("Swift", introduced: "6.2")
}

在编辑 Swift 文档时显示其实时预览。


## 概述

Swift 工具链提供了 DocC，它可以为你的 Swift 包编译文档。你可以把编译好的文档分发给开发者，也可以托管这些内容。本项目的文档正是用它制作的！阅读 [Swift 组织网站上的文档](https://www.swift.org/documentation/docc/)，可以进一步了解 DocC。

借助 VS Code 的 Swift 扩展，你可以在编辑文档的同时并排查看它的实时预览。
你可以通过编辑器右上角的 Preview Swift Documentation 按钮，或在命令面板中调用 `Swift: Preview Documentation` 来使用此功能。

这会打开一个新的编辑器窗格，显示渲染后的文档：

![演示如何启动文档实时预览的动画。](docc-live-preview.gif)

> Note: 此功能仅在 macOS 或 Linux 上使用 Swift 6.2 或更高版本的工具链时可用。

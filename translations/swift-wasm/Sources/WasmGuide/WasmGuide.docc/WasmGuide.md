# ``WasmGuide``

在浏览器内外运行 Swift：与 JavaScript 互操作，并移植现有代码。

@Metadata {
    @DisplayName("WebAssembly (Wasm)")
    @TitleHeading("Platforms")
}

## 概述

关于初始设置、构建你的第一个应用以及编辑器配置，请参阅 Swift.org 上的官方文章 [WebAssembly Swift SDK 入门](https://swift.swiftgg.team/documentation/articles/wasm-getting-started.html)。

环境设置好之后，你就可以深入阅读下面的主题，进一步了解如何用 Swift 构建强大的 [WebAssembly](https://webassembly.org) 应用。

## JavaScript 互操作

在浏览器中运行 Swift 是 WebAssembly 的一种常见用例。在不使用高层库的情况下，可能需要从 Swift 直接调用 JavaScript，以访问 [Web API](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Client-side_APIs/Introduction) 或 [DOM API](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)。

关于如何从 Swift 与 JavaScript 交互，详情请参阅 [JavaScriptKit 文档](https://swiftpackageindex.com/swiftwasm/JavaScriptKit/documentation/javascriptkit)。

## Topics

- <doc:Porting>
- <doc:Testing>
- <doc:Concurrency>
- <doc:Debugging>
- <doc:Troubleshooting>
- <doc:ImportingExportingFunctions>
- <doc:Multithreading>

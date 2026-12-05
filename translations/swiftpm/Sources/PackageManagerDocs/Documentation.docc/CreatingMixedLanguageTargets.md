# 创建混合语言 target

在单个 target 中组合 Swift 和 C/C++/Objective-C 源文件。

## 概述

采用 6.5 或更高工具版本的 Swift 包中的 target 可以利用 Swift 的互操作特性，同时包含 Swift 和 C/C++/Objective-C 源文件。

### 导出底层 Clang 模块

Swift 模块可以重新导出一个同名的底层 Clang 模块，通过一次导入就为客户端提供统一的 Swift 和 C API。要创建带有底层 Clang 模块的混合语言 target，请为包含 Swift 源文件的 target 指定 `publicHeadersPath`。默认情况下，SwiftPM 会按照以下规则为 `publicHeadersPath` 中的头文件生成模块映射：

- 如果公共头文件目录中包含 `module.modulemap` 文件，则使用该文件，不会生成模块映射。使用显式的 `module.modulemap` 时，务必确保它定义的模块名称与该 target 的 Swift 模块名称一致。
- 如果公共头文件目录中包含一个基本名称与模块名称相同的头文件，则会以该头文件作为伞头文件生成模块映射。
- 如果公共头文件目录中包含一个名称与模块名称相同的目录，该目录中包含一个基本名称同样与模块名称相同的头文件，并且顶层公共头文件目录中没有其他内容，则会以该头文件作为伞头文件生成模块映射。
- 否则，会以公共头文件目录作为伞目录生成模块映射。

编译该 target 的 Swift 源文件时，会隐式导入底层 Clang 模块，从而可以在该 target 的 Swift 源文件中使用其 API。Swift 模块还会重新导出底层 Clang 模块，这样任何导入该 target 的 Swift API 的 Swift 客户端也都能访问其底层 Clang 模块中定义的 API。

### 配置桥接头文件

除了将 C/C++/Objective-C 接口组织为 Clang 模块之外，混合源文件 target 还可以指定一个桥接头文件。桥接头文件让模块中的 Swift 源文件可以导入非模块化的 C/C++/Objective-C 代码。target 可以在其 `swiftSettings` 列表中指定 `bridgingHeader` 选项来配置桥接头文件：
```swift
  .target(
    name: "MyTarget",
    swiftSettings: [
      .bridgingHeader("My-Bridging-Header.h", visibility: .internal)
    ]
  )
```
桥接头文件的路径相对于 target 的源代码目录指定，并且不能位于该 target 的公共头文件目录中。桥接头文件的可见性可以是 `.public` 或 `.internal`，它决定了通过桥接头文件导入的 API 能否出现在使用方的公开声明中。普通（库）target 只允许导入可见性为 `.internal` 的桥接头文件，以确保它们向下游 target 呈现一致的接口。现有的 `interoperabilityMode` 设置决定了如何解释桥接头文件。

一般而言，包作者应尽可能将 C 代码模块化，而不是使用桥接头文件。不过，在大型现有 C 代码库中首次采用 Swift 时，模块化可能会耗费大量资源。桥接头文件非常适合用来促进 Swift 的渐进式采用，它让包能够快速实现互操作，同时在较长的时间内逐步完成全面的模块化。

### 向 C/C++/Objective-C 客户端公开 Swift 生成的头文件

Swift 模块会提供一个生成的头文件，用于向 C/C++/Objective-C 代码（包括同一 target 中的源文件）公开带有 `@c`/`@objc` 标注的 API：
```c
   #include "MyTarget-Swift.h" // C/C++ clients
   #import "MyTarget-Swift.h"  // Objective-C clients
```
如果混合语言 target 带有底层 Clang 模块，SwiftPM 在生成模块映射时会自动将 Swift 生成的头文件包含到该模块中。

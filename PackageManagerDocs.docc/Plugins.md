# 插件

@Metadata {
    @Available("Swift", introduced: "5.6")
}

使用构建插件或命令插件扩展包管理器的功能。

## 概述

Swift 包管理器的部分功能可以通过*插件*进行扩展。使用 Swift 包管理器提供的 `PackagePlugin` API 编写包插件。<!-- link to docs needed --> 这与包清单的实现方式类似——都是按需运行的 Swift 代码，用来生成包管理器所需的信息。

包管理器为插件定义了两个扩展点：

- term 构建插件：自定义的构建工具任务，提供在构建之前或构建期间运行的命令。要了解如何添加已有的构建插件，请参阅 <doc:EnableBuildPlugin>；要编写自己的构建插件，请参阅 <doc:WritingBuildToolPlugin>。

- term 命令插件：通过 `swift package` 命令行界面运行的自定义命令。要了解如何添加已有的命令插件，请参阅 <doc:EnableCommandPlugin>；要编写自己的命令插件，请参阅 <doc:WritingCommandPlugin>。

### 插件的能力

插件可以访问包模型的一种表示。命令插件还可以调用包管理器提供的服务，来构建和测试应用该插件的包中所定义的产品和 target。

每个插件都在独立于包管理器的进程中运行。在支持沙盒的平台上，包管理器会把插件包裹在沙盒中，阻止其访问网络以及尝试写入文件系统中的任意位置。所有插件都可以写入一个临时目录。

需要修改包源代码的自定义命令插件可以声明这一需求。如果用户同意，包管理器会授予其对包目录的写权限。构建工具插件不能修改包的源代码。

### 创建插件

创建插件时，在包清单中将插件表示为 `pluginTarget` 类型的 target。如果它需要提供给其他包使用，还要包含一个对应的 `pluginProduct` target。插件的源代码通常位于包中 `Plugins` 目录下的某个目录里，但这一位置可以自定义。

插件通过定义自身的*能力*（capability）来声明它实现了哪个扩展点。这决定了包管理器调用它时所用的入口点，也决定了插件可以执行哪些操作。

### 参考资料

- “Meet Swift Package plugins”[WWDC22 讲座](https://developer.apple.com/videos/play/wwdc2022-110359)
- “Create Swift Package plugins”[WWDC22 讲座](https://developer.apple.com/videos/play/wwdc2022-110401)

## Topics

### 启用插件

- <doc:EnableCommandPlugin>
- <doc:EnableBuildPlugin>

### 编写插件

- <doc:WritingCommandPlugin>
- <doc:WritingBuildToolPlugin>

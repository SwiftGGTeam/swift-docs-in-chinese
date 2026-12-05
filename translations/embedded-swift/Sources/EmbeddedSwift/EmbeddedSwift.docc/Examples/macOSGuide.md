# 在 macOS 上试用嵌入式 Swift

使用嵌入式 Swift 为你的主机操作系统构建一个简单的程序。

## 概述

虽然 macOS 和 Linux 这样的桌面操作系统并不是嵌入式 Swift 的典型目标，但你**完全可以**使用嵌入式 Swift 模式为它们构建代码。这对于做实验、试用嵌入式 Swift，或者针对某段并不真正需要实体设备就能运行的代码快速迭代想法都很有用。

嵌入式 Swift 中最简单的程序就是一个普通的“Hello, World”：

```swift
// HelloEmbedded.swift
print("Hello, Embedded Swift 😊")
```

直接调用 `swiftc` 编译器就可以将它构建成可执行文件，不过我们需要添加一些标志来启用嵌入式 Swift，同时启用全模块优化（Whole Module Optimization）。

```shell
$ swiftc HelloEmbedded.swift -o HelloEmbedded -enable-experimental-feature Embedded -wmo
```

这样会生成一个普通的可执行二进制文件，我们可以立即运行它：

```shell
$ ./HelloEmbedded
Hello, Embedded Swift 😊
```
好极了！我们的第一个*主机端*嵌入式 Swift 程序成功运行了！

## 细节

仔细观察会发现，这个二进制文件*实际上并不依赖操作系统中的 Swift 运行时*（所有嵌入式 Swift 二进制文件都自带其运行时和标准库依赖），但它仍然是一个*动态链接的可执行文件*，因此从嵌入式的意义上说，它并不是完全独立的：

```shell
$ otool -L HelloEmbedded
HelloEmbedded:
        /usr/lib/libSystem.B.dylib (compatibility version 1.0.0, current version 1000.0.0)
```

不过，用于构建这个可执行文件的那个唯一的目标文件，是由编译器以与真正的嵌入式构建相同的方式生成的。如果我们要求编译器和链接器尽量减小输出的体积并移除所有未使用的代码，就可以看到，这个二进制文件除了 `libSystem` 中的 `putchar` 之外没有任何其他依赖，而且机器码段非常小（`__text` 段中只有 176 字节）：

```shell
$ swiftc HelloEmbedded.swift -o HelloEmbedded -enable-experimental-feature Embedded -wmo -Osize -Xlinker -dead_strip

$ nm -um HelloEmbedded
                 (undefined) external _putchar (from libSystem)

$ size -m HelloEmbedded
Segment __TEXT: 16384
        Section __text: 176
...
```

相比之下，如果不使用嵌入式 Swift 标志进行编译，我们就能看到它对操作系统中 Swift 运行时的依赖：

```shell
$ swiftc HelloEmbedded.swift -o HelloEmbedded

$ otool -L HelloEmbedded
HelloEmbedded:
        /usr/lib/libSystem.B.dylib (compatibility version 1.0.0, current version 1000.0.0)
        /usr/lib/swift/libswiftCore.dylib (compatibility version 1.0.0, current version 0.0.0)
        /usr/lib/swift/libswiftSwiftOnoneSupport.dylib (compatibility version 1.0.0, current version 0.0.0)
```

## 下一步

- [嵌入式 Swift 愿景文档](https://github.com/swiftlang/swift-evolution/blob/main/visions/embedded-swift.md)会向你概述嵌入式 Swift 的方法和目标，以及嵌入式 Swift 语言子集究竟包含哪些内容。
- GitHub 上的[嵌入式 Swift 示例项目集](https://github.com/swiftlang/swift-embedded-examples)展示了 Swift 如今可以在哪些嵌入式设备上运行，这些示例也可以用作你自己项目的模板。
- [工具页面](https://swift.swiftgg.team/tools/#editors)提供了在编辑器中设置 Swift 集成的指南，以启用索引、自动补全、跳转到定义等功能。
- [Swift 论坛](https://forums.swift.org/)是提问、反馈意见或分享你的酷炫项目的最佳去处。

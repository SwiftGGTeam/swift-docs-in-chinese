# 创建 Swift 包

将可执行代码或可共享代码打包成一个独立的 Swift 包。

## 概述

Swift 包是一个包含源代码和依赖的目录，其根目录下有一个 `Package.swift` 清单文件。Swift 包可以提供库、可执行文件、测试、插件和宏。包清单定义了包中包含的内容，而清单本身也是用 Swift 编写的。[PackageDescription 的 API 参考](https://developer.apple.com/cn/documentation/packagedescription)定义了用于组装包清单的类型、属性和函数。

### 创建库包

Swift 包管理器支持使用 <doc:PackageInit> 创建包。默认情况下，包管理器会创建一个侧重于提供库的包结构。例如，你可以创建一个目录，然后运行 `swift package init` 命令来创建包：
```bash
$ mkdir MyPackage
$ cd MyPackage
$ swift package init
```
所生成的结构遵循包管理器的约定，并提供了一个可以完整运行的示例。除了包清单之外，Swift 源文件按 target 名称归集在 `Sources` 目录下，测试同样按 target 名称归集在 `Tests` 目录下：
```
├── Package.swift
├── Sources
│   └── MyPackage
│       └── MyPackage.swift
└── Tests
    └── MyPackageTests
        └── MyPackageTests.swift
```
你可以立即使用 <doc:SwiftBuild> 和 <doc:SwiftTest>：
```bash
$ swift build
$ swift test
```
### 创建可执行包

Swift 包管理器还可以创建一个结构更简单、侧重于构建可执行文件的新包。例如，创建一个目录，然后使用 `--type executable` 选项运行 `init` 命令，就能得到一个提供“Hello World”可执行文件的包：
```bash
$ mkdir MyExecutable
$ cd MyExecutable
$ swift package init --type executable
$ swift run
Hello, World!
```
还有一个额外的选项，可以创建基于 `swift-argument-parser` 的命令行可执行文件，便于解析命令行参数和组织命令。在 <doc:PackageInit> 中将 `type` 选项设为 `tool` 即可。与 `executable` 模板一样，它也可以完整运行，并且同样会打印“Hello World”。

### 创建宏包

Swift 包管理器可以为自定义宏生成样板代码：
```bash
$ mkdir MyMacro
$ cd MyMacro
$ swift package init --type macro
$ swift build
$ swift run
The value 42 was produced by the code "a + b"
```
这会创建一个包含以下内容的包：

- 一个 `.macro` 类型的 target，以及它对 [swift-syntax](https://github.com/swiftlang/swift-syntax) 的必要依赖；
- 一个包含宏代码的库 `.target`；
- 一个用于运行宏的 `.executableTarget`；
- 一个用于测试宏实现的 `.testTarget`。

> note: 一个 `.testTarget` 不能依赖另一个 `.testTarget`。要解决这个问题，请创建一个非测试 target，供该测试 target 依赖。如果将“仅用于测试”的 target 添加为非测试 target 的依赖，运行时会出现错误（示例如下）。
>
>    ```
>    dyld[67034]: Library not loaded: @rpath/libTesting.dylib
>    Referenced from: <30F1D85A-75C7-358C-B169-96E34550501C> /Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/swift-package
>    Reason: tried: '/usr/lib/swift/libTesting.dylib' (no such file, not in dyld cache), '/System/Volumes/Preboot/Cryptexes/OS/usr/lib/swift/libTesting.dylib' (no such file), '/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/libTesting.dylib' (no such file), '/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/PackageFrameworks/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/PackageFrameworks/libTesting.dylib' (no such file), '/Users/jappleseed/Library/Developer/Toolchains/swift-DEVELOPMENT-SNAPSHOT-2026-04-01-a.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Users/jappleseed/Library/Developer/Toolchains/swift-DEVELOPMENT-SNAPSHOT-2026-04-01-a.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/usr/lib/swift/libTesting.dylib' (no such file, not in dyld cache), '/System/Volumes/Preboot/Cryptexes/OS/usr/lib/swift/libTesting.dylib' (no such file), '/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/libTesting.dylib' (no such file), '/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/PackageFrameworks/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Users/jappleseed/git/swiftlang/swift-package-manager-3/.build/out/Products/Debug/PackageFrameworks/libTesting.dylib' (no such file), '/Users/jappleseed/Library/Developer/Toolchains/swift-DEVELOPMENT-SNAPSHOT-2026-04-01-a.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Users/jappleseed/Library/Developer/Toolchains/swift-DEVELOPMENT-SNAPSHOT-2026-04-01-a.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file), '/System/Volumes/Preboot/Cryptexes/OS/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift-6.2/macosx/libTesting.dylib' (no such file)
>    ```


示例宏 `StringifyMacro` 在 [表达式宏（Expression Macros）](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0382-expression-macros.md)的 Swift Evolution 提案以及 WWDC 视频 [编写 Swift 宏（Write Swift macros）](https://developer.apple.com/cn/videos/play/wwdc2023/10166) 中都有介绍。更多文档请参阅 [Swift 编程语言](https://doc.swiftgg.team/documentation/the-swift-programming-language/macros/)一书中有关宏的内容。

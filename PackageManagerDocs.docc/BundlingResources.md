# 在 Swift 包中捆绑资源

向 Swift 包中添加资源文件，并在代码中访问它们。

## 概述

如果你在 `Package.swift` 文件中声明了 `// swift-tools-version: 5.3` 或更高版本，就可以在 Swift 包中将资源与源代码捆绑在一起。例如，Swift 包可以包含资源目录（asset catalog）、测试夹具等。

### 添加资源文件

包管理器会将 target 源代码目录中发现的非源代码文件视为资源，其作用域限定在该 target 内。例如，`MyLibrary` target 的所有资源默认位于 `Sources/MyLibrary` 中。为了轻松地区分资源和源文件，请创建并使用一个子文件夹来存放资源。例如，将所有资源文件放入名为 `Resources` 的目录中，这样所有资源文件都位于 `Sources/MyLibrary/Resources` 中。

### 显式声明或排除资源

要添加编译器不会自动处理的资源，请在包清单中将其显式声明为资源。如果你使用 Xcode 构建包，它会自动处理多种类型的资源。

例如，要将文件 `text.txt` 作为资源包含进来，请将该文件添加到 `Sources/MyLibrary/Resources` 中。然后将文件名添加到 target 的资源列表中，从而将其显式声明为包资源：
```swift
targets: [
    .target(
        name: "MyLibrary",
        resources: [
            .process("Resources/text.txt")]
    ),
]
```
上面的示例使用 [process(_:localization:)](https://developer.apple.com/documentation/PackageDescription/Resource/process(_:localization:)) 来标识资源。当你显式声明资源时，需要选择一条规则来决定 Swift 如何处理该资源文件。可选的规则包括：

- term 处理规则：在大多数情况下，请使用 [process(_:localization:)](https://developer.apple.com/documentation/PackageDescription/Resource/process(_:localization:))。它会要求编译器根据你构建包的目标平台，对该类型的资源应用所有已知的处理。例如，对于支持图像优化的平台，Xcode 可能会优化图像文件。如果你对一个目录路径应用处理规则，Xcode 会递归地将该规则应用到目录中的所有文件。如果某个资源没有可用的特殊处理，编译器会将该资源原样复制到资源 bundle 的顶层目录。

- term 复制规则：某些 Swift 包可能要求资源文件保持原样，或者要求资源保留特定的目录结构。使用 [copy(_:)](https://developer.apple.com/documentation/PackageDescription/Resource/copy(_:)) 函数可以应用此规则，将资源原样复制到资源 bundle 的顶层。如果你向复制规则传入一个目录路径，编译器会保留该目录的结构。

如果某个文件位于 target 的文件夹中，而你不希望它成为包资源，请将其传给 target 构造器的 `exclude` 参数。例如，如果源代码目录中有一个名为 `instructions.md` 的文件，它只供本地使用，不打算被捆绑，请使用 `exclude`：
```swift
targets: [
    .target(
        name: "MyLibrary",
        exclude:["instructions.md"]
    ),
]
```
一般来说，应避免将非资源文件放在 target 的源代码文件夹中。如果无法做到这一点，也不要逐个排除每个文件，而是将所有要排除的文件放到一个目录中，然后把该目录路径添加到排除文件数组中。对于 target 的 `Sources` 目录中无法识别的文件，Swift 包管理器会向你发出警告。

### 在代码中访问资源

如果某个 target 包含资源，编译器会为每个模块创建一个资源 bundle，以及一个用于访问它的 [Bundle](https://developer.apple.com/cn/documentation/Foundation/Bundle) 内部静态扩展。使用该扩展来定位包资源。例如，使用以下代码获取随包捆绑的属性列表的 URL：
```swift
let settingsURL = Bundle.module.url(forResource: "settings", withExtension: "plist")
```
> Important: 始终使用 `Bundle.module` 访问资源。
> 包不应对资源的确切位置做任何假设。

如果你希望依赖你的 Swift 包的 App 能够使用某个包资源，请为它声明一个公共常量。例如，使用以下代码将一个属性列表文件公开给使用你的 Swift 包的 App：
```swift
let settingsURL = Bundle.module.url(forResource: "settings", withExtension: "plist")
```
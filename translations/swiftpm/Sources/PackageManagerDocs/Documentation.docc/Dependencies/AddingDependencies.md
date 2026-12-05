# 为 Swift 包添加依赖

在你的包中使用其他 Swift 包、系统库或二进制依赖。

## 概述

要依赖另一个 Swift 包，需要定义一个依赖；如果它是远程依赖，还要定义对其版本的要求。然后将该依赖的某个产品添加到你的一个或多个 target 中。

远程依赖需要一个用 URL 表示的位置，以及对包管理器可使用版本的要求。

下面的示例展示了一个依赖 [PlayingCard](https://github.com/apple/example-package-playingcard) 的包，它使用 `from` 要求至少为 `4.0.0` 版本，并允许使用在依赖解析时可获取的、直到下一个主版本之前的任何其他版本。然后，它将产品 `PlayingCard` 用作 target `MyPackage` 的依赖：

```swift
// swift-tools-version:6.1
import PackageDescription

let package = Package(
    name: "MyPackage",
    dependencies: [
        .package(url: "https://github.com/apple/example-package-playingcard.git", 
                 from: "4.0.0"),
    ],
    targets: [
        .target(
            name: "MyPackage",
            dependencies: [
                .product(name: "PlayingCard", 
                         package: "example-package-playingcard")
            ]
        ),
        .testTarget(
            name: "MyPackageTests",
            dependencies: ["MyPackage"]
        ),
    ]
)
```

当你调用 <doc:SwiftRun> 或 <doc:SwiftBuild> 时，包管理器会自动解析包。你也可以使用命令 <doc:PackageResolve> 显式地解析包。关于解析包版本的更多信息，请参阅 <doc:ResolvingPackageVersions>。

### 约束依赖版本

在声明远程依赖时约束它的版本。包管理器使用 git 标签（按语义化版本解释）来识别包的可用版本。

> Note: 包版本的标签应包含语义化版本的全部三个部分：主版本号、次版本号和修订号。只包含其中一个或两个部分的标签不会被解释为语义化版本。

在声明依赖时使用版本要求来限制包管理器可以选择的版本。版本要求可以是一个语义化版本范围、一个具体的语义化版本、一个分支名称或一个提交哈希。[Package.Dependency](https://docs.swiftgg.team/latest/documentation/packagedescription/package/dependency) 的 API 参考文档定义了可使用的方法。

### 带有 trait 的包

trait 在 Swift 6.1 中引入，它允许包提供额外的 API，这些 API 可能包含可选依赖。包应当通过 trait 来提供包核心功能之外的 API。例如，一个包可以提供实验性 API、需要额外依赖的可选 API，或者并非关键、开发者可能只想在特定情况下启用的功能。

如果一个包提供了 trait，而你在依赖它时没有定义要使用的 trait，那么该包会使用它的默认 trait 集合。在下面的示例中，依赖 `example-package-playingcard` 会使用它的默认 trait（如果它提供了的话）：
```swift
dependencies: [
  .package(url: "https://github.com/swiftlang/example-package-playingcard", 
           from: "4.0.0")
]
```

要确定一个包提供了哪些 trait（包括它的默认 trait），可以查看它的 `Package.swift` 清单，或者使用 <doc:PackageShowDependencies> 打印出已解析的依赖及其 trait。

启用一个 trait 应当只会扩展包所提供的 API。如果一个包提供了默认 trait，你可以在声明依赖时声明一个空的 trait 集合，从而选择不使用这些 trait。下面的依赖声明示例在不启用任何 trait 的情况下使用该依赖，即使该包通常会提供一组默认启用的 trait：

```swift
dependencies: [
  .package(url: "https://github.com/swiftlang/example-package-playingcard", 
           from: "4.0.0",
           traits: [])
]
```

Swift 包管理器根据项目中完整的依赖图来确定要启用的 trait。为某个依赖启用的 trait 是所有依赖它的包所请求的 trait 的并集。例如，如果你选择不使用任何 trait，但你使用的另一个依赖在使用同一个包时启用了某些 trait，那么该包会以启用了这些被请求 trait 的方式来使用这个依赖。

> Note: 禁用默认 trait 可能会使你所使用的依赖中的部分 API 不再可用。

要了解如何为包提供 trait，请参阅 <doc:PackageTraits>。

### 本地依赖

要将本地包用作依赖，请使用 [package(name:path:)](https://developer.apple.com/documentation/packagedescription/package/dependency/package(name:path:)) 或 [package(path:)](https://developer.apple.com/documentation/packagedescription/package/dependency/package(path:))，并通过该包的本地路径来定义它。本地依赖不强制执行版本约束，而是使用你提供的路径下现有的版本。

### 系统库依赖

除了依赖 Swift 包之外，你还可以依赖系统库或预编译的二进制依赖。

关于将系统提供的库用作依赖的更多信息，请参阅 <doc:AddingSystemLibraryDependency>。

### 适用于 Apple 平台的预编译二进制 target

要添加对预编译二进制 target 的依赖，请在 target 列表中指定一个 `.binaryTarget`：对于可下载的 target，使用 [binarytarget(name:url:checksum:)](https://developer.apple.com/documentation/packagedescription/target/binarytarget(name:url:checksum:))；对于本地二进制文件，使用 [binarytarget(name:path:)](https://developer.apple.com/documentation/packagedescription/target/binarytarget(name:path:))。添加二进制 target 后，你可以将它添加到任何其他 target 的依赖列表中。

关于识别和验证二进制 target 的更多信息，请参阅 [识别二进制依赖](https://developer.apple.com/cn/documentation/xcode/identifying-binary-dependencies)。关于创建二进制 target 的更多信息，请参阅 [创建多平台二进制框架包](https://developer.apple.com/cn/documentation/xcode/creating-a-multi-platform-binary-framework-bundle)。

### 使用 artifact bundle 的预编译二进制 target

`.binaryTarget` 可以依赖以 `.artifactbundle` 形式分发的 C-ABI 静态库。artifact bundle 适用于所有平台，包括 Apple 平台。在 Apple 以外的平台上，由于无法使用 XCFramework，artifact bundle 是分发预编译二进制 target 的唯一方式。Swift 包管理器通过 [SE-0482](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0482-swiftpm-static-library-binary-target-non-apple-platforms.md) 引入了对静态库的支持。

关于 artifact bundle 必须提供的完整 `info.json` 清单结构，请参阅 <doc:ArtifactBundleReference>。

## Topics

- <doc:ResolvingPackageVersions>
- <doc:PackageTraits>
- <doc:ResolvingDependencyFailures>
- <doc:AddingSystemLibraryDependency>
- <doc:ExampleSystemLibraryPkgConfig>
- <doc:EditingDependencyPackage>

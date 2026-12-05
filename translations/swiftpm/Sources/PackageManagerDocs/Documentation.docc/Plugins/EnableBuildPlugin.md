# 启用构建插件

@Metadata {
    @Available("Swift", introduced: "5.6")
}

使用来自其他包的构建插件扩展包管理器。

## 概述

包插件可供定义它的包使用；如果存在对应的插件产品，那么任何直接依赖于定义该插件的包的其他包也都可以使用它。

### 添加依赖

要使用在其他包中定义的插件，请添加对定义该插件的包的依赖。例如，要使用 [swift-openapi-generator](https://github.com/apple/swift-openapi-generator)，请添加以下依赖：

```swift
let package = Package(
    // name, platforms, products, etc.
    dependencies: [
        // other dependencies
        .package(url: "https://github.com/apple/swift-openapi-generator",
                 from: "1.0.0"),
    ],
    targets: [
        // targets
    ]
)
```


这个插件可以根据 OpenAPI 定义文件为客户端和服务端生成模型和桩代码。

### 确定要启用插件的 target

将插件添加到每个需要应用它的 target 上。例如，下面的示例在可执行 target 上启用了 OpenAPI 生成器插件：

```swift
let package = Package(
    name: "Example",
    dependencies: [
        .package(url: "https://github.com/apple/swift-openapi-generator",
                 from: "1.0.0"),
    ],
    targets: [
        .executableTarget(
            name: "MyExample",
            plugins: [
                .plugin(name: "OpenAPIGenerator", 
                        package: "swift-openapi-generator")
            ]
        )
    ]
)
```
包管理器在构建该可执行 target 时，会调用插件，并向其传入所应用 target 的简化版包模型。插件返回的所有构建命令都会被纳入构建图，并在构建过程中的适当时机运行。

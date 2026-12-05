# 使用 trait 提供可配置的包

定义一个或多个包 trait，为包提供默认功能和可配置的功能。

## 概述

在 6.1 版本之前，Swift 包的每个版本都只提供一组不可配置的 API。从 Swift 6.1 开始，包可以提供 trait，用于表达包中可配置的 API。

使用 trait 来启用包核心 API 之外的额外 API。例如，一个 trait 可以启用实验性 API、需要额外依赖的可选扩展功能，或者你可能只想在特定情况下启用的功能。

构建包时指定的 trait 只在你正在构建的包内生效。如果你的包想要使用某个依赖包中的 trait，需要在它的依赖中写明所需的 trait。

> Note: 启用 trait 时，不要移除或禁用公共 API。

在定义 trait 的包内，trait 表现为条件编译。Swift 包管理器将已启用的 trait 暴露为条件编译块（例如 `#if YourTrait`），你可以用它们在代码中有条件地启用导入或使用不同的编译路径。

trait 名称的命名空间限定在定义它的包内。一个包中的 trait 名称不会影响任何其他包。trait 名称必须是 [有效的 Swift 标识符](https://doc.swiftgg.team/documentation/the-swift-programming-language/lexicalstructure/#标识符)，此外还允许使用字符 `-` 和 `+`。不要使用 `default` 或 `defaults` 作为 trait 名称（无论大小写如何）。不允许使用这些值，是为了避免与包定义的默认 trait 相混淆。

### 声明 trait

创建 trait 来定义额外的功能，并在包清单的 [traits](https://docs.swiftgg.team/latest/documentation/packagedescription/package/traits) 属性中定义它。使用 [`.default(enabledTraits:)`](https://docs.swift.org/latest/documentation/packagedescription/trait/default(enabledtraits:)) 提供包默认使用的 trait 集合。如果你没有定义默认启用的 trait 集合，Swift 包管理器默认不会启用任何 trait。

下面的示例展示了一个默认启用的 trait `FeatureA`：

```swift
// ...
traits: [
    .trait(name: "FeatureA"),
    .default(enabledTraits: ["FeatureA"]),
],
// ...
```

trait 也可以表示一组其他 trait，这让你可以将多个功能组合在一起。下面的示例定义了三个 trait，以及另一个同时启用 `FeatureB` 和 `FeatureC` 两个 trait 的 trait（`B-and-C`）：

```swift
// ...
traits: [
    .trait(name: "FeatureA"),
    .trait(name: "FeatureB"),
    .trait(name: "FeatureC"),
    .trait(name: "B-and-C", enabledTraits: ["FeatureB", "FeatureC"]),
    .default(enabledTraits: ["FeatureA"]),
],
// ...
```

在上面的示例中，默认 trait 是 `FeatureA`。

> Note: 如果更改包的默认 trait 集合会移除 API，那么这属于语义化版本中的主版本变更。添加 trait 不属于主版本变更。

Swift 包管理器将 trait 视为纯粹的增量功能，并在构建图中的所有包之间统一已启用的 trait。设计 trait 时，应让它们启用额外的 API（以及所需的依赖，如果有的话）。

#### 定义互斥的 trait

包清单格式不支持声明互斥的 trait。在极少数需要提供互斥 trait 的情况下，请在代码中防范这种情况：

```swift
#if FeatureA && FeatureC
#error("FeatureA and FeatureC are mutually exclusive")
#endif // FeatureA && FeatureC
```

> Note: 提供互斥的 trait 可能会在开发者同时启用它们时导致编译错误。

### 依赖带有 trait 的包

没有指定 trait 的包依赖会以启用默认 trait 的方式使用该包。要启用特定的 trait，请将它们添加到包依赖声明的 `traits` 参数中。

下面的示例展示了如何在同时启用 `defaults` 和 `YAML` 两个 trait 的情况下依赖 `swift-configuration`：

```swift
dependencies: [
    .package(
        url: "https://github.com/apple/swift-configuration.git",
        from: "1.0.0",
        traits: [
            .defaults,
            "YAML"
        ]
    ),
]
```

> Tip: 当你为依赖指定 trait 时，你就显式地定义了要启用哪些 trait。默认 trait 不会被自动包含。如果要同时使用默认 trait 和额外的 trait，请将 `.defaults` 添加到你指定的 trait 列表中。

### 在代码中使用 trait

使用 trait 的名称进行条件编译。将该 trait 对应的额外 API 包裹在条件编译块中。例如，如果定义并启用了 trait `FeatureA`，编译器就会看到并编译函数 `additionalAPI()`：

```swift
#if FeatureA
public func additionalAPI() {
  // ...
}
#endif // FeatureA
```

### 使用 trait 启用条件依赖

你可以使用 trait 来可选地引入某个依赖，或者引入启用了特定 trait 的依赖，以支持你通过 trait 暴露的功能。为此，请将所需的依赖添加到清单的 `dependencies` 声明中，然后针对包中定义的一个或多个 trait 使用条件依赖，将该依赖添加到 target 中。

下面的示例展示了一个包清单的相关部分，它定义了 trait `FeatureB`，以及一个仅在该 trait 启用时才使用的本地依赖：

```swift
// ...
traits: [
    "FeatureB"
    // this trait exists only within *this* package
],
dependencies: [
    .package( 
        path: "../some/local/path",
        traits: ["DependencyFeatureTrait"] 
    // this enables the trait DependencyFeatureTrait on 
    // the local dependency at ../some/local/path.
    )
]
// ... 
targets: [
    .target(
        name: "MyTarget",
        dependencies: [
            .product(
                name: "MyAPI",
                package: "MyDependency",
                condition: .when(traits: ["FeatureB"]) 
    // if the FeatureB trait is enabled in *this* package, then
    // the `MyAPI` product is included as a dependency for `MyTarget`.
            )
        ]
    ),
]
```

下面的代码用该 trait 的条件编译包裹导入语句，并定义了使用该依赖的额外 API：

```swift
#if FeatureB
    import MyAPI
#endif // FeatureB

// ...

#if FeatureB
    public func additionalAPI() {
        MyAPI.provideExtraFunctionality()
        // ...
    }
#endif // FeatureB
```

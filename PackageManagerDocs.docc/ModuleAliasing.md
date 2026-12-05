# 模块别名

@Metadata {
    @Available("Swift", introduced: "5.7")
}

为模块创建别名，避免包中的 target 或其依赖之间发生命名冲突。

## 概述

当你向包中添加依赖时，来自不同包的模块之间可能会发生命名冲突。`Logging` 或 `Utils` 这样的模块名就是常见的例子。为了解决冲突，**从 Swift 5.7 起**，包管理器在为 target 定义依赖时提供了 `moduleAliases` 参数。你可以为原本会冲突的模块定义新的唯一名称，而无需修改任何源代码。

请注意以下额外要求：
* 被设置别名的模块必须是纯 Swift 模块：由于很可能发生符号冲突，不支持 ObjC/C/C++/Asm。同样，应避免使用 `@objc(name)`。
* 由于会影响名称修饰（mangling）和序列化，被设置别名的模块不能是预构建的二进制文件，即只能基于源代码。
* 被设置别名的模块不应传给 `NSClassFromString(...)` 这类（直接或间接）将 String 转换为模块中某个类型的运行时调用，因为这样的调用会失败。
* 如果映射到被设置别名的模块的 target 包含资源，这些资源应当是资源目录（asset catalog）、本地化字符串，或者不需要显式模块名的资源。
* 如果被设置别名的模块所属的产品与另一个产品名称冲突，那么这些产品中最多只能有一个是非自动（non-automatic）库类型。


### 使用方法

模块别名在 target 的依赖中以字典参数的形式定义，其中键是发生冲突的原始模块名，值是用户定义的新唯一名称：

```swift
    targets: [ 
        .target(
            name: "MyTarget",
            dependencies: [ 
                .product(
                    name: "Utils",
                    package: "MyPackage",
                    moduleAliases: ["Utils": "MyPackageUtils"]
                )
            ]
        )
    ]
```

这会把 `MyPackage` 包中的 `Utils` 模块重命名为用户定义的新唯一名称，在这个例子中是 `MyPackageUtils`；二进制文件的名称将是 `MyPackageUtils.swiftmodule`。被依赖的包无需修改源代码或清单。

要使用设置了别名的模块，根包可以使用新的唯一名称，即 `import MyPackageUtils`，以明确表示它导入的是来自 `MyPackage` 的工具模块。

下面通过一个示例更详细地说明如何使用模块别名。

#### 示例

在下面的示例中，包 `App` 从包 `swift-draw` 中导入了模块 `Utils` 和 `Logging`。它还想添加另一个包依赖 `swift-game`，并导入该包提供的模块 `Utils` 和 `Game`。`Game` 模块从同一个包中导入了 `Logging`。

```
 App
   |— Module Utils (from package ‘swift-draw’)
   |— Module Logging (from package ‘swift-draw’)
   |— Module Utils (from package ‘swift-game’)
   |— Module Game (from package ‘swift-game’)
        |— Module Logging (from package ‘swift-game’)
```

`swift-game` 的包清单
```
{
    name: "swift-game",
    products: [
        .library(name: "Utils", targets: ["Utils"]),
        .library(name: "Game", targets: ["Game"]),
    ],
    targets: [
        .target(name: "Game", dependencies: ["Logging"]),
        .target(name: "Utils", dependencies: []),
        .target(name: "Logging", dependencies: [])
    ]
}
```

`swift-draw` 的包清单
```
{
    name: "swift-draw",
    products: [
        .library(name: "Utils", targets: ["Utils"]),
        .library(name: "Logging", targets: ["Logging"]),
    ],
    targets: [
        .target(name: "Utils", dependencies: []),
        .target(name: "Logging", dependencies: []),
    ]
}
```

##### 分析冲突

###### Utils 模块

`swift-draw` 和 `swift-game` 都提供了同名模块 `Utils`，因此产生了冲突。为了解决这一冲突，现在可以使用新参数 `moduleAliases` 来区分它们。

`App` 的包清单
```
    targets: [
        .executableTarget(
            name: "App",
            dependencies: [
                .product(name: "Utils",
                         package: "swift-draw"),
                .product(name: "Utils",
                         package: "swift-game",
                         moduleAliases: ["Utils": "SwiftGameUtils"]),
            ])
    ]
```

这会把包 `swift-game` 中的 `Utils` 模块重命名为 `SwiftGameUtils`；二进制文件的名称将是 `SwiftGameUtils.swiftmodule`。

要使用设置了别名的模块，`App` 可以引用新的、带包限定的名称，即 `import SwiftGameUtils`。正如预期的那样，它已有的 `import Utils` 语句仍然引用包 `swift-draw` 中的 `Utils` 模块。

注意，这两个依赖产品的名称是重复的，即二者都叫 `Utils`，这在默认情况下是不允许的。不过，在使用模块别名时，只要不会创建同名产品文件，就允许这样做。这意味着它们必须都是自动库类型，或者其中最多只有一个是静态库、动态库（dylib）、可执行文件，或者任何其他会以产品名创建文件或目录的类型。

###### 传递依赖的 Logging 模块

与前面 `Utils` 的冲突类似，`swift-draw` 和 `swift-game` 两个包都包含同名模块 `Logging`，因此产生了冲突。尽管 `App` 并没有直接从 `swift-game` 导入 `Logging`，这个冲突的模块仍然需要加以区分。

我们可以再次使用 `moduleAliases`，如下所示。

`App` 的包清单
```
    targets: [
        .executableTarget(
            name: "App",
            dependencies: [
                // Utils module aliasing:
                .product(name: "Utils",
                         package: "swift-draw"),
                .product(name: "Utils",
                         package: "swift-game",
                         moduleAliases: ["Utils": "SwiftGameUtils"]),
                // Logging module aliasing:
                .product(name: "Logging",
                         package: "swift-draw"),
                .product(name: "Game",
                         package: "swift-game",
                         moduleAliases: ["Logging": "SwiftGameLogging"]),
            ])
    ]
```

`swift-game` 中的 `Logging` 模块被重命名为 `SwiftGameLogging`，`Game` 源文件中所有对 `Logging` 的引用都会按 `SwiftGameLogging` 进行编译。与前面一样，`swift-game` 包无需修改源代码或清单。

如果需要定义更多别名，可以用逗号分隔添加，如下所示。

```
    moduleAliases: ["Utils": "SwiftGameUtils", "Logging": "SwiftGameLogging"]),
```

### 覆盖模块别名

如果上游定义的模块别名在下游发生冲突，可以通过链式方式覆盖它们：在下游的 `moduleAliases` 参数中添加一个条目，以冲突的别名作为键，并提供一个唯一的值。由于包标识符在包中是唯一的，按照惯例将它用作新模块别名的前缀，有助于避免更多冲突，因为它可以作为模块公认的唯一名称。

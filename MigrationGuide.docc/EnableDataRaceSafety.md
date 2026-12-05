# 启用数据竞争安全检查

使用 Swift 6 获得完整的数据竞争安全检查，或者为现有的 Swift 5 项目添加检查。

要为 Swift 项目启用数据竞争安全检查，请使用 Swift 6 语言模式。Swift 6 默认会启用完整的数据竞争安全检查。

## 启用 Swift 6 语言模式

### 在 Swift 包中使用 Swift 6 模式

如果 `Package.swift` 文件使用的 `swift-tools-version` 为 `6.0`，就会为所有 target 启用 Swift 6 语言模式。你仍然可以使用 `Package` 的 `swiftLanguageModes` 属性为整个包设置语言模式。你也可以使用新的 `swiftLanguageMode` 构建设置，根据需要逐个 target 地更改语言模式：

```swift
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        // Uses the default tools language mode (6)
        .target(
            name: "FullyMigrated",
        ),
        // Still requires 5
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

注意，如果你的包需要继续支持更早的 Swift 工具链版本，同时又想按 target 使用 `swiftLanguageMode`，那么你需要为 6 之前的工具链创建一个特定版本的清单。例如，如果你想继续支持 5.9 及以上的工具链，可以准备一个清单 `Package@swift-5.9.swift`：
```swift
// swift-tools-version: 5.9

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(
            name: "FullyMigrated",
        ),
        .target(
            name: "NotQuiteReadyYet",
        )
    ]
)
```

再为 Swift 6.0 及以上的工具链准备另一个 `Package.swift`：
```swift
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        // Uses the default tools language mode (6)
        .target(
            name: "FullyMigrated",
        ),
        // Still requires 5
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

如果你只是想在 Swift 6 语言模式可用时使用它（同时继续支持旧模式），可以只保留一个 `Package.swift`，并以兼容的方式指定版本：
```swift
// swift-tools-version: 5.9

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(
            name: "FullyMigrated",
        ),
    ],
    // `swiftLanguageVersions` and `.version("6")` to support pre 6.0 swift-tools-version.
    swiftLanguageVersions: [.version("6"), .v5]
)
```

### 在命令行调用中使用 Swift 6 模式

在调用 Swift 包管理器的命令行时，可以使用 `-Xswiftc` 标志传入 `-swift-version 6`：

```
~ swift build -Xswiftc -swift-version -Xswiftc 6
~ swift test -Xswiftc -swift-version -Xswiftc 6
```

直接在命令行中运行 `swift` 或 `swiftc` 时，要启用 Swift 6 语言模式，请传入 `-swift-version 6`：

```
~ swift -swift-version 6 main.swift
```

### 在 Xcode 中使用 Swift 6 模式

你可以将“Swift Language Version”构建设置设为“6”，以控制 Xcode 项目或 target 的语言模式。

#### 设置 XCConfig

你也可以在 xcconfig 文件中将 `SWIFT_VERSION` 设置为 `6`：

```
// In a Settings.xcconfig

SWIFT_VERSION = 6;
```

## 以警告形式启用数据竞争安全检查

对于处于 Swift 5 或更早语言模式的 Swift target 或包，你可以逐个模块地处理项目中的数据竞争安全问题。在开启 Swift 6 语言模式之前，可以先以警告形式启用编译器的 actor 隔离检查和 `Sendable` 检查，以评估你在消除数据竞争方面的进展。

可以使用 `-strict-concurrency` 编译器标志，以警告形式启用完整的数据竞争安全检查。

### 在 Swift 包中进行检查

如果使用 Swift 5.9 或 Swift 5.10 工具，要为 Swift 包中的某个 target 启用完整的并发检查，请在该 target 的 Swift 设置中使用 [`SwiftSetting.enableExperimentalFeature`](https://docs.swift.org/swiftpm/documentation/packagedescription/swiftsetting/enableexperimentalfeature(_:_:))：

```swift
.target(
  name: "MyTarget",
  swiftSettings: [
    .enableExperimentalFeature("StrictConcurrency")
  ]
)
```

如果使用 Swift 6.0 或更高版本的工具，请在 Swift 6 之前语言模式的 target 的 Swift 设置中使用 [`SwiftSetting.enableUpcomingFeature`](https://docs.swift.org/swiftpm/documentation/packagedescription/swiftsetting/enableupcomingfeature(_:_:))：

```swift
.target(
  name: "MyTarget",
  swiftSettings: [
    .enableUpcomingFeature("StrictConcurrency")
  ]
)
```

采用 Swift 6 语言模式的 target 会无条件启用完整检查，不需要修改任何设置。

### 在命令行调用中进行检查

直接在命令行中运行 `swift` 或 `swiftc` 时，要启用完整的并发检查，请传入 `-strict-concurrency=complete`：

```
~ swift -strict-concurrency=complete main.swift
```

在调用 Swift 包管理器的命令行时，可以使用 `-Xswiftc` 标志传入 `-strict-concurrency=complete`：

```
~ swift build -Xswiftc -strict-concurrency=complete
~ swift test -Xswiftc -strict-concurrency=complete
```

在按照下一节所述将该标志永久添加到包清单之前，这种方式可以用来评估并发警告的数量。

### 在 Xcode 中进行检查

要在 Xcode 项目中启用完整的并发检查，请在 Xcode 构建设置中将“Strict Concurrency Checking”设置为“Complete”。

#### 设置 XCConfig

另外，你也可以在 xcconfig 文件中将 `SWIFT_STRICT_CONCURRENCY` 设置为 `complete`：

```
// In a Settings.xcconfig

SWIFT_STRICT_CONCURRENCY = complete;
```

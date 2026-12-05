# 迁移到即将推出的语言特性

将你的项目迁移到即将推出的语言特性。

可以通过 `-enable-upcoming-feature <FeatureName>` 标志在 Swift 编译器中启用即将推出的语言特性。其中一些特性还支持迁移模式。这种模式并不会真正启用相应的特性，而是产生带有必要修复建议（fix-it）的编译器警告，使现有代码在源码层面和二进制层面都与该特性兼容。这类迁移的具体语义取决于各个特性，详情请参阅[相应的文档](https://docs.swiftgg.team/latest/documentation/diagnostics/upcoming-language-features)。

## SwiftPM

> Note: 此功能仍在积极开发中。为获得最佳效果，请使用 [nightly 快照](https://swift.swiftgg.team/install)进行测试。

`swift package migrate` 会进行构建并应用迁移修复建议，从而实现半自动化迁移。请确保从干净的工作区（没有任何已暂存或未暂存的改动）和可以正常构建的状态开始：应用修复建议要求没有构建错误，并且会*原地*修改包中的文件。

例如，要将包中的所有 target 迁移到 `NonisolatedNonsendingByDefault`：
```sh
swift package migrate --to-feature NonisolatedNonsendingByDefault
```

或者使用 `--targets` 一次迁移一个 target：
```sh
swift package migrate --targets TargetA --to-feature NonisolatedNonsendingByDefault
```

这会启动一次构建，应用所有迁移修复建议，然后更新清单：
```
> Starting the build.
... regular build output with migration diagnostics ...
> Applying fix-its.
> Updating manifest.
```

使用你常用的版本控制工具查看改动，例如 `git diff`：
```diff
diff --git a/Package.swift b/Package.swift
index a1e587c..11097be 100644
--- a/Package.swift
+++ b/Package.swift
@@ -14,10 +14,16 @@ let package = Package(
     targets: [
         .target(
             name: "TargetA",
+            swiftSettings: [
+                .enableUpcomingFeature("NonisolatedNonsendingByDefault"),
+            ]
         ),
     ]

diff --git a/Sources/packtest/packtest.swift b/Sources/packtest/packtest.swift
index 85253f5..8498bb5 100644
--- a/Sources/TargetA/TargetA.swift
+++ b/Sources/TargetA/TargetA.swift
@@ -1,5 +1,5 @@
 struct S: Sendable {
-  func alwaysSwitch() async {}
+  @concurrent func alwaysSwitch() async {}
 }
```

在某些情况下，对于较复杂的包，在包清单中为 target 自动应用即将推出的特性可能会失败，例如设置被提取到一个变量中，再应用到多个 target 上：
```
error: Could not update manifest for 'TargetA' (unable to find array literal for 'swiftSettings' argument). Please enable 'NonisolatedNonsendingByDefault' features manually.
```

如果出现这种情况，请手动添加 `.enableUpcomingFeature("SomeFeature")` Swift 设置来完成迁移：
```swift
// swift-tools-version: 6.2

let targetSettings: [SwiftSetting] = [
    // ...
    .enableUpcomingFeature("NonisolatedNonsendingByDefault")
]

let targetSettings:
let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(
            name: "TargetA",
            swiftSettings: targetSettings
        ),
    ]
)
```

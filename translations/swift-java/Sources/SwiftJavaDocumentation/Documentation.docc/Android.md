# Android

在 Android 上使用 swift-java 的提示和模式。

## 概述

### 主 actor 与 UI 线程

在 Android 应用中使用 Swift 时，提交到 Swift 主执行器的工作默认不会被执行，因此需要与宿主环境进行集成。如果没有这种集成，切换到主 actor 的异步工作可能会停止推进。这既适用于从 Java 直接调用的公开 Swift API，也适用于 Swift 库内部对主 actor 的使用。

[swift-android-native](https://github.com/swift-android-sdk/swift-android-native/tree/main#running-work-on-the-android-main-thread) 的实现就是这种集成的一个例子。它可以在 Android 的 UI 线程上运行 Swift 的主 actor。

### R8/Proguard 规则

由于 swift-java 使用了 JNI 和反射 API，必须告诉 R8 优化器保留被包装的类型。否则它们会被从 APK/AAR 中剥离，对它们的调用会在运行时崩溃。

`SwiftKit` Java 库已经包含一个 [Proguard 使用方文件（consumer file）](https://developer.android.com/topic/performance/app-optimization/library-optimization)，R8 会自动检测到它，因此所有 `org.swift.swiftkit` 类型都已被忽略。不过，你仍然必须为你自己的类型提供规则。

例如，如果你的库的 Java 包是 `org.swift.exampleapp`，请将以下规则添加到你的 proguard 文件中：

```
-keep class org.swift.exampleapp.** { *; }
-keep interface org.swift.exampleapp.** { *; }
```

### Android 核心库脱糖

如果你在 Android 项目中使用了[核心库脱糖（Core Library Desugaring）](https://developer.android.com/studio/write/java8-support)，请启用 `AndroidCoreLibraryDesugaring` trait，以便 SwiftJava 能够找到被脱糖重新放置到 `j$` 包中的类（例如，`java.util.Optional` 会变为 `j$.util.Optional`）：

```swift
let package = Package(
  name: "MyProject",
  products: [
    // ...
  ],
  dependencies: [
    .package(url: "https://github.com/swiftlang/swift-java", from: "...", traits: ["AndroidCoreLibraryDesugaring"]),
  ],

  targets: [
    // ...
  ]
)
```

启用这个 trait **并不会**把固定的 `java.*` -> `j$.*` 映射写死到二进制文件中。相反，它会启用一个运行时探测：SwiftJava 第一次需要解析某个可脱糖的类时，会检查 `j$` 名称在当前进程中是否确实可以加载（每个类名只检查一次，结果在进程的整个生命周期内缓存），否则就回退到原来的 `java.*` 名称。

### Android SDK 可用性

包装 Android SDK（`android.jar`）时，你可以向 `swift-java wrap-java` 提供可选的 `--android-api-version-file` 选项。

这个文件包含 Android API 的可用性信息，swift-java 在生成包装代码时会将其纳入考虑。因此，所有 API 都会使用 Swift 的 `@available` 标注各自的可用性：

```swift
#if compiler(>=6.3)
@available(Android 3 /* Cupcake */, *)
@available(Android, deprecated: 29, message: "Deprecated in Android API 29 /* Android 10 */")
#endif
@JavaClass("com.example.OldVersionedClass")
open class OldVersionedClass: JavaObject {
}
```

会为「since」「deprecated」和「removed」属性生成相应的标注。

> Note: 要使用 Android 平台可用性，你必须至少使用 Swift 6.3，该版本引入了 `Android` 平台。

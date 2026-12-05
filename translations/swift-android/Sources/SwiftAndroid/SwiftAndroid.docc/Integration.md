# 集成

将 Swift 构建与 Android 工具和框架集成

## Gradle

添加一个自定义 Gradle 任务，用来调用 `swift build`，并将生成的 `.so` 复制到 `jniLibs/` 中：

```kotlin
tasks.register<Exec>("buildSwiftLibrary") {
    workingDir = file("${rootDir}/swift")
    commandLine("swift", "build",
        "--swift-sdk", "aarch64-unknown-linux-android28",
        "-c", "release", "--static-swift-stdlib")
}
```

## Swift 包管理器

```shell
$ swift build --swift-sdk aarch64-unknown-linux-android28
```

## 资源

- [Swift SDK for Android——入门](https://swift.swiftgg.team/documentation/articles/swift-sdk-for-android-getting-started.html)
- [swift-java](https://github.com/swiftlang/swift-java)——Java/Kotlin 互操作
- [swift-android-action](https://github.com/marketplace/actions/swift-android-action)——GitHub Actions
- [Swift 论坛](https://forums.swift.org/)

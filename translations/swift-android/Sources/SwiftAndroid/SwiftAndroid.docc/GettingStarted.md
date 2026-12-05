# 入门

安装 Swift 工具链、Android NDK 以及 Swift SDK for Android

## 概述

开发需要三个组件：

1. **Swift 工具链**——使用 [swiftly](https://github.com/swiftlang/swiftly) 安装：`swiftly install latest`
2. **Android NDK**——从 [developer.android.com](https://developer.android.com/ndk/downloads) 下载（推荐 r27d 及以上版本）
3. **Swift SDK for Android**——使用 `swift sdk install` 安装（参阅 [swift.org](https://swift.swiftgg.team/documentation/articles/swift-sdk-for-android-getting-started.html)）

## Hello World

```shell
$ swift package init --type executable
$ swift build --swift-sdk aarch64-unknown-linux-android28
$ adb push .build/aarch64-unknown-linux-android28/debug/HelloWorld /data/local/tmp/
$ adb shell /data/local/tmp/HelloWorld
Hello, world!
```

## 目标三元组

| 架构 | 三元组 |
|---|---|
| ARM64 | `aarch64-unknown-linux-android28` |
| ARM32 | `armv7-unknown-linux-androideabi28` |
| x86_64 | `x86_64-unknown-linux-android28` |

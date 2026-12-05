# 为 Android 构建

交叉编译 Swift 代码，并将其打包到 Android 应用中

## 概述

Android 上的 Swift 采用交叉编译：你在 macOS 或 Linux 主机上构建，编译器生成面向 Android 的原生 ARM 或 x86_64 二进制文件。

```shell
$ swift build --swift-sdk aarch64-unknown-linux-android28
```

## 条件编译

使用 `#if os(Android)` 为 Android 编写条件编译代码：

```swift
#if os(Android)
import Android
#elseif canImport(Darwin)
import Darwin
#endif
```

## Foundation

在非 Apple 平台上，Foundation 的网络类型需要单独导入：

```swift
import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
```

## JNI 集成

使用 `@_cdecl` 将 Swift 函数导出给 JNI：

```swift
@_cdecl("Java_com_example_MyClass_hello")
func hello(env: UnsafeMutablePointer<JNIEnv>, thisObj: jobject) -> jstring {
    return env.pointee.pointee.NewStringUTF(env, "Hello from Swift")!
}
```

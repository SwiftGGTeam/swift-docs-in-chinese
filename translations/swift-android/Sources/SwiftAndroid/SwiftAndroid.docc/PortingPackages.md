# 将 Swift 包移植到 Android

调整现有的 Swift 包，使其能够在 Android 上构建和运行

## 概述

许多 Swift 包只需极少改动即可为 Android 构建。典型的流程是：先尝试构建，再用条件编译修复平台相关的代码，最后在设备上测试。

## 适合移植的包

- 业务逻辑、算法、数据结构
- 网络和 API 客户端
- 解析器、格式化器、编码器/解码器
- SQLite 及其他数据库访问

## 条件导入

```swift
#if canImport(Darwin)
import Darwin
#elseif canImport(Android)
import Android
#elseif canImport(Glibc)
import Glibc
#endif
```

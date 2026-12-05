# 使用 anyAppleOS 可用性（UseAnyAppleOSAvailability）

一个可选启用的警告：当多个平台的引入版本相同时，建议将一组按平台分别编写的 `@available` 规范替换为单个 `anyAppleOS` 规范。

## 概述

`anyAppleOS` 是一个元平台，涵盖所有从 26.0 开始使用统一版本号的 Apple 平台。当一个声明至少在 `macOS`、`iOS`、`tvOS` 和 `watchOS` 上以相同的引入版本可用时，单个 `anyAppleOS` 规范就能更简洁地表达同样的意图。

该警告需要选择启用，默认处于禁用状态。使用以下方式启用它：

```
-Wwarning UseAnyAppleOSAvailability
```

或者使用 `-Werror UseAnyAppleOSAvailability` 将其提升为错误。

## 示例

简写形式的分组可用性：

```swift
@available(macOS 26, iOS 26, tvOS 26, watchOS 26, *)
func foo() {} // warning: use '@available(anyAppleOS 26, *)' instead of platform specific '@available' attributes with the same version

// Suggested replacement
@available(anyAppleOS 26, *)
func foo() {}
```

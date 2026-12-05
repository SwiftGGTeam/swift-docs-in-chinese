# 解读 bug 标识符

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

了解测试库如何解读开发者提供的 bug 标识符。

## 概述

测试库支持两种不同的方式来标识 bug：

1. 一个链接到该 bug 更多信息的 URL；以及
2. 该 bug 在其关联的 bug 跟踪系统中的唯一标识符。

- Note: 本文中所说的“bug”也可能被称为“issue”。为了避免与测试库中的 ``Issue`` 类型混淆，本文统一将它们称为“bug”。

一个 bug 可以同时具有关联的 URL *和*关联的唯一标识符。它必须至少具有其中之一，测试库才能正确地解读它。

要使用 URL 创建 ``Bug`` 的实例，请使用 ``Trait/bug(_:_:)`` trait。在编译时，测试库会验证给定的字符串能否按照 [RFC 3986](https://www.ietf.org/rfc/rfc3986.txt) 被解析为 URL。

要使用 bug 的唯一标识符创建 ``Bug`` 的实例，请使用 ``Trait/bug(_:id:_:)-10yf5`` trait。测试库不要求 bug 的唯一标识符符合任何特定格式，但会将以 `"FB"` 开头的唯一标识符解读为指向通过 [Apple 反馈助理](https://feedbackassistant.apple.com)跟踪的 bug。为方便起见，你也可以使用 ``Trait/bug(_:id:_:)-3vtpl``，直接传入一个整数作为 bug 的标识符。

### 示例

| Trait 函数 | 推断出的 bug 跟踪系统 |
|-|-|
| `.bug(id: 12345)` | 无 |
| `.bug(id: "12345")` | 无 |
| `.bug("https://www.example.com?id=12345", id: "12345")` | 无 |
| `.bug("https://github.com/swiftlang/swift/pull/12345")` | [Swift 项目的 GitHub Issues](https://github.com/swiftlang/swift/issues) |
| `.bug("https://bugs.webkit.org/show_bug.cgi?id=12345")` | [WebKit Bugzilla](https://bugs.webkit.org/) |
| `.bug(id: "FB12345")` | Apple 反馈助理 | <!-- SEE ALSO: rdar://104582015 -->
<!--
| `.bug(id: "#12345")` | 当前仓库的 GitHub Issues（如果托管在 GitHub 上） |
-->

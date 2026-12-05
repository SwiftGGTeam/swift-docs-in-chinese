# ``SwiftApplePlatforms``

为 iOS、iPadOS、macOS、watchOS、tvOS 和 visionOS 构建和发布应用。

@Metadata {
    @DisplayName("Apple 平台")
    @TitleHeading("Platforms")
}

## 概述

Swift 是在 Apple 各平台上构建应用的主要语言，它与 Xcode、Apple 的 SDK 以及 SwiftUI 和 UIKit 等框架深度集成。

请访问 [Apple 开发者文档](https://developer.apple.com/documentation/technologies)，了解各平台特有的 API、框架和指南。

### 平台支持

根据 [SP-0001，Swift 平台支持分级](https://github.com/swiftlang/swift-evolution/blob/main/policies/0001-platform-support-tiers.md)，Apple 平台是**第 1 级**（Tier 1）平台。macOS 是工具链宿主平台——你在 macOS 上使用 Swift 进行开发，并部署到 macOS 本身，或者部署到 iOS、watchOS 和 tvOS。

| 平台 | 部署 | 最低版本 |
|---|---|---|
| macOS | 开发和部署 | 10.13 |
| iOS | 仅部署 | 11.0 |
| watchOS | 仅部署 | 4.0 |
| tvOS | 仅部署 | 11.0 |

在 macOS 上，Swift 包管理器、SourceKit-LSP、LLDB 调试器和 Swift REPL 都可以使用。在 iOS、watchOS 和 tvOS 上，只有调试器适用，因为这些平台的应用是在 macOS 上构建的，而不是在设备本身上构建的。

Apple Inc. 负责对 Apple 平台的支持，并要求影响这些平台的更改在合并之前必须通过拉取请求测试。请参阅[在 macOS 上安装 Swift](https://swift.swiftgg.team/getting-started/#on-macos) 开始使用，或者查看完整的[平台支持矩阵](https://swift.swiftgg.team/platform-support/)，了解 Apple 平台与 Swift 支持的其他所有平台相比如何。

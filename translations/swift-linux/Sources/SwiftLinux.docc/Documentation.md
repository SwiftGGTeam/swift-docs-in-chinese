# ``SwiftLinux``

在 Linux 上构建和托管库、应用与服务。

@Metadata {
    @DisplayName("Linux")
    @TitleHeading("平台")
}

## 概述

根据 [SP-0001，Swift 平台支持分级](https://github.com/swiftlang/swift-evolution/blob/main/policies/0001-platform-support-tiers.md)，Linux 是**第 1 级**（Tier 1）平台，同时也是工具链宿主平台。Swift 项目提供官方的工具链构建版本，因此你既可以在 Linux 上开发 Swift，也可以在 Linux 上部署 Swift。

### 平台支持

| 发行版 | 最低版本 |
|---|---|
| Ubuntu | 22.04 |
| Debian | 12 |
| Fedora | 41 |
| Amazon Linux | 2023 |
| Red Hat Universal Base Image | 9 |

每个受支持的发行版都包含同一套工具：Swift 包管理器、SourceKit-LSP、LLDB 调试器和 Swift REPL。

Apple Inc. 负责 Linux 的支持，并要求影响 Linux 的变更在合并之前必须通过拉取请求测试。请参阅[在 Linux 上安装 Swift](https://swift.swiftgg.team/getting-started/#on-linux) 来开始使用，或者查看完整的[平台支持矩阵](https://swift.swiftgg.team/platform-support/)，了解 Linux 与 Swift 支持的其他所有平台相比如何。

## Topics

- <doc:ServerGuides>

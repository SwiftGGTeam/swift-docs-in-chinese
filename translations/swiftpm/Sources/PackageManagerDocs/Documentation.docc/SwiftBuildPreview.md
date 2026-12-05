# [6.3] 预览 Swift Build 构建系统集成

了解、使用并预览包管理器的下一代构建系统。

@Metadata {
    @Available("Swift", introduced: "6.3")
}

## 概述

Swift 包管理器正在预览新的构建系统 [Swift Build](https://github.com/swiftlang/swift-build)，用于替代当前的原生构建系统。本文档概述了预览的当前状态、主要差异以及已知问题。


我们鼓励你在自己的项目中[试用](#如何使用-Swift-Build-构建系统)新的构建系统，并[报告](#报告问题)你遇到的任何问题。

有关迁移到 Swift Build 的更多信息，请参阅[这篇论坛帖子](https://forums.swift.org/t/evolving-swiftpm-builds-with-swift-build/77596)。

## 迁移计划

Swift Build 的集成分为以下几个阶段：

1. **预览阶段**（当前）——测试并收集反馈
2. **功能对等**——解决剩余的差距和平台问题
3. **默认迁移**——将 Swift Build 切换为默认构建系统
4. **弃用旧构建系统**——逐步淘汰 `native` 和 `xcode` 构建系统

## 如何使用 Swift Build 构建系统

要参与预览，请在运行 Swift 包管理器命令时加上 `--build-system swiftbuild` 标志：

```bash
swift build --build-system swiftbuild
swift test --build-system swiftbuild
swift run --build-system swiftbuild
```

## 主要改进和差异


- **`--static-swift-stdlib`**：更严格的校验（报错而不是静默忽略）
  - 原生构建系统在某些平台上会静默忽略此选项；Swift Build 现在会报错。
  - 在支持静态库之前，Swift Build 构建系统在 Windows 上会报错。请参阅 [Windows Swift SDK 即将发生的变化](https://forums.swift.org/t/upcoming-changes-to-windows-swift-sdks/81313)。

### 详细差异

#### 与 xcodebuild 对等的资源支持
- 使用 `--build-system swiftbuild` 以 Apple 平台为目标时，如果包中包含资源目录（asset catalog）、storyboard、Metal 源文件等类型的资源，SwiftPM 现在会始终应用与 xcodebuild 相同的资源规则。

#### Swift 驱动程序集成
- `--use-integrated-swift-driver` 命令行选项被视为已弃用。`--build-system swiftbuild` 总是使用基于库的 Swift 驱动程序。
- 在受支持的平台上，`--build-system swiftbuild` 会使用显式构建的 Clang 和 Swift 模块。

#### 增强的诊断信息
- 原生构建系统与 Swift Build 构建系统在日志和诊断信息上存在差异

#### 其他

- 以 Apple 平台为目标时，`--build-system swiftbuild` 支持构建通用二进制文件。调用示例：`swift build --build-system swiftbuild --arch arm64 --arch x86_64`
- Swift Build 构建系统会将构建产物输出到不同的位置。使用 `swift build --show-bin-path <other build arguments>` 来确定构建输出的位置。

## 已知问题


### Windows 平台
- Swift Build 不支持 CodeView 调试信息格式。
  - **跟踪**：[swiftlang/swift-package-manager#9302](https://github.com/swiftlang/swift-package-manager/issues/9302)
  - **影响**：在 Windows 上的调试能力受限。

### Linux 平台
- 在部分 Linux 平台上存在覆盖率报告问题
  - **跟踪**：[swiftlang/swift-package-manager#9600](https://github.com/swiftlang/swift-package-manager/issues/9600)

### 功能差距

- `swift run --repl` 命令可能无法导入某些模块。
  - **跟踪**：[swiftlang/swift-package-manager#8846](https://github.com/swiftlang/swift-package-manager/issues/8846)

- Swift Build 不为 `scudo` 和 `fuzzer` 提供 sanitizer 支持。
  - **跟踪**：[swiftlang/swift-package-manager#9448](https://github.com/swiftlang/swift-package-manager/issues/9448)
  - **影响**：测试和调试能力受限。

- Swift Build 不支持 `--enable-parseable-module-interfaces` 选项。
  - **跟踪**：[swiftlang/swift-package-manager#9324](https://github.com/swiftlang/swift-package-manager/issues/9324)

- 在某些平台上，启用覆盖率执行测试可能会失败。
  - **跟踪**：[swiftlang/swift-package-manager#9588](https://github.com/swiftlang/swift-package-manager/issues/9588)

- Swift SDK 和 toolset.json 文件在大多数情况下无法正常工作。
  - **跟踪**：[swiftlang/swift-package-manager#9346](https://github.com/swiftlang/swift-package-manager/issues/9346)

- Swift Build 不支持测试 target 依赖其他测试 target。
  - **变通方法**：为该测试 target 创建一个非测试 target 供其依赖。
  - **跟踪**：[swiftlang/swift-package-manager#9458](https://github.com/swiftlang/swift-package-manager/issues/9458)

- 在 `release` 配置下预期会失败的 `native` 构建，使用 Swift Build 时可能不会失败
  - **跟踪**：[swiftlang/swift-package-manager#8984](https://github.com/swiftlang/swift-package-manager/issues/8984)

- Swift Build 不支持 `--explicit-target-dependency-import-check` 标志。
  - **跟踪**：[swiftlang/swift-package-manager#9620](https://github.com/swiftlang/swift-package-manager/issues/9620)

- Swift Build 不会将环境变量传递给插件工具。
  - **跟踪**：[swiftlang/swift-package-manager#9122](https://github.com/swiftlang/swift-package-manager/issues/9122)

- Swift Build 不支持可执行产品与库产品名称重叠（不区分大小写）。
  - **跟踪**：[swiftlang/swift-package-manager#9184](https://github.com/swiftlang/swift-package-manager/issues/9184)

## 报告问题

报告问题时请按照以下步骤操作：

1. 查看上面列出的[已知问题](#已知问题)，确认你的问题尚未被发现。
2. 如果你的问题不在列表中，请在 GitHub 上[提交新问题](https://github.com/swiftlang/swift-package-manager/issues)。
3. 在报告中包含以下信息：
   - 失败的确切命令
   - 完整的错误输出
   - 系统信息（操作系统、Swift 版本等）
   - 同一命令在原生构建系统下是否能正常工作


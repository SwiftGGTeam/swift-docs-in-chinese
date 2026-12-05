# swift sdk

对 Swift SDK 执行操作。

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
    @Available("Swift", introduced: "6.1")
}

## Overview

默认情况下，Swift 包管理器会为运行它的主机平台编译代码。Swift 6.1 引入了 SDK（通过 [SE-0387](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0387-cross-compilation-destinations.md)）来支持交叉编译。

SDK 与创建它们所用的工具链紧密耦合。受支持的 SDK 由 Swift 项目分发：macOS 和 Linux 的 SDK 可通过[安装页面](https://www.swift.org/install/)上的链接获取，Windows 的 SDK 则包含在发行版中。

此外，Swift 项目还提供了工具仓库 [swift-sdk-generator](https://github.com/swiftlang/swift-sdk-generator)，你可以用它为自己选择的平台创建自定义 SDK。

## Topics 

### 安装 SDK
- <doc:SDKInstall>

### 列出 SDK
- <doc:SDKList>

### 移除 SDK
- <doc:SDKRemove>

### 配置 SDK
- <doc:SDKConfigure>

### 已弃用的命令
- <doc:SDKConfigurationSet>
- <doc:SDKConfigurationShow>
- <doc:SDKConfigurationReset>


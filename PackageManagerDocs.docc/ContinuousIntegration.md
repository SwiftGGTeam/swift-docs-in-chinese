# 持续集成工作流

使用现有的持续集成配置构建 Swift 包，并在现有的 CI 流水线中准备使用包依赖的 App。

## 概述

*持续集成*（*CI*）是指将 App 的构建、分析、测试、归档和发布过程自动化并加以简化，以确保 App 始终处于可发布状态。大多数包含或依赖 Swift 包的项目都不需要额外配置。

## 使用包依赖的预期版本

为了确保 CI 工作流的可靠性，请确认它使用了合适版本的包依赖。SwiftPM 会将依赖解析的结果记录在包顶层的 `Package.resolved` 文件中。如果该文件存在，执行依赖解析时就会使用它。

运行 <doc:PackageUpdate> 可以将依赖更新到符合条件的最新版本，并更新 `Package.resolved`。关于解析和更新依赖的更多信息，请参阅 <doc:ResolvingPackageVersions>。


## 提供凭据

要解析需要身份验证的包依赖（例如私有包），请为你的 CI 配置提供凭据。包管理器会遵从机器的 SSH 配置——不需要额外设置。对于私有包，请使用基于 SSH 的 Git URL 并配置 SSH 凭据。你可能还需要在运行 CI 任务的用户的 `~/.ssh` 目录中设置 `known_hosts` 文件。

[Jenkins](https://www.jenkins.io/doc/book/using/using-credentials)、[Github Action](https://docs.github.com/en/free-pro-team@latest/actions/reference/authentication-in-a-workflow)、[TravisCI](https://docs.travis-ci.com/user/private-dependencies) 和 [CircleCI](https://circleci.com/docs/2.0/gh-bb-integration/#security) 等 CI 服务都提供了设置 SSH 密钥的方式，或者其他访问私有仓库的手段。由于包管理器使用 git 克隆仓库，因此不需要额外设置；包管理器会遵从机器的 SSH 和 Git 配置。

## 使用 xcodebuild

在基于 macOS 的 CI 主机上构建时，你可以使用命令行工具 `xcodebuild`。`xcodebuild` 使用 Xcode 内置的 Git 工具连接仓库。

在许多情况下，你无需更改 xcodebuild 连接仓库的方式。不过，某些场景要求你使用 git 配置，例如 URL 重映射、使用代理或高级 SSH 配置。要让 xcodebuild 使用你 Mac 上安装的 Git 及其配置，而不是 Xcode 内置的 Git 工具，请向 xcodebuild 命令传入 `-scmProvider system`。

关于在持续集成工作流中使用 xcodebuild 的更多信息，请访问[在持续集成工作流中构建 Swift 包或使用 Swift 包的 App](https://developer.apple.com/documentation/swift_packages/building_swift_packages_or_apps_that_use_them_in_continuous_integration_workflows)。

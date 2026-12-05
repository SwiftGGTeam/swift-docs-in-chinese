# 解析和更新依赖

协调并约束包的依赖。

## 概述

包管理器会把依赖解析的结果记录在包顶层一个名为 `Package.resolved` 的文件中。当这个文件存在，并且你正在为依赖树的顶层（叶子）包解析依赖时，包管理器会把 `Package.resolved` 文件用作依赖版本的缓存。对于作为库使用、或以其他方式作为另一个 Swift 项目的依赖而被引入的包，Package.resolved 文件不会锁定其依赖版本。如果一个包是作为另一个包的依赖被解析的，那么在这次解析中会忽略它自己的 `Package.resolved` 文件。

大多数 SwiftPM 命令在运行前都会隐式地执行依赖解析，如果依赖无法解析，就会报错并取消执行。

### 解析依赖

运行 <doc:PackageResolve> 来解析依赖，解析时会考虑 `Package.swift` 清单中当前的版本约束，以及 `Package.resolved` 这个已解析版本文件。对于带有 `Package.resolved` 文件的包，只要其中记录的版本仍然符合条件，`resolve` 命令就会解析到这些版本。如果你想明确使用 `Package.resolved` 中写入的依赖，请在调用 `swift resolve` 时使用 `--force-resolved-versions`。例如，要强制依赖与 `Package.resolved` 中定义的版本保持一致，请使用：

```bash
swift package resolve --force-resolved-versions
```

如果已解析版本文件发生了变化（例如队友通过源代码管理共享了一次更新），下一次 `resolve` 命令会尝试更新包的依赖，使其与该文件一致。大多数情况下，除非 `Package.swift` 清单或 `Package.resolved` 文件发生了变化，否则 resolve 命令不会做任何更改。

### 更新依赖

运行 <doc:PackageUpdate> 可以把包的依赖更新到符合条件的最新版本，这也会同时更新 `Package.resolved` 文件。

### 协调包的依赖版本

对于叶子 Swift 项目（即不被用作依赖的项目），你可以使用 `Package.resolved` 来协调它所使用的依赖版本。例如，你可以把 `Package.resolved` 文件保存在源代码管理中，或者在本地解析后将其传给容器镜像的构建流程，以确保另一次构建使用相同版本的依赖。

`Package.resolved` 只能帮助叶子项目把依赖解析到它所定义的特定版本。对于被其他 Swift 项目用作依赖的库或包，它不提供任何依赖版本锁定。例如，如果你的包提供了一个库，并且签入了 `Package.resolved`，那么依赖你的库的包会忽略这些版本，转而选择符合条件的最新版本。关于约束依赖版本的更多信息，请参阅 <doc:AddingDependencies>。

如果 `Package.resolved` 不存在，每个用户或构建系统都会各自解析依赖版本，只有在运行 <doc:PackageUpdate> 时才会更新，而新用户会从每个依赖符合条件的最新版本开始。如果 `Package.resolved` 文件存在，任何需要依赖的命令（例如 <doc:SwiftBuild> 或 <doc:SwiftRun>）都会尝试解析到该文件中记录的依赖版本。

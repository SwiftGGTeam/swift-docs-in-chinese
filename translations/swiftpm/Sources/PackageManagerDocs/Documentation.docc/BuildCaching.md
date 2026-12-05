# 配置构建缓存

在分支、工作树和持续集成运行之间复用编译结果，以加快重复构建的速度。

## 概述

许多工作流会多次编译相同的代码。例如：

- 在本地切换两个分支，每次切换都要增量地重新构建包的大部分内容
- 在多个 Git 工作树中构建相同的代码，每个工作树都从空的构建目录开始
- 在持续集成（CI）环境中反复构建相同的代码，而该环境每次运行都会执行干净构建

传统的增量构建在这些工作流中帮不上忙，因为它们依赖时间戳和构建目录中的中间文件。SwiftPM 则为 Swift 和 C 编译等任务提供了基于内容的缓存。构建系统会根据每个任务的输入（包括源文件、编译器命令行和导入的模块）计算缓存键。当某个任务的缓存键与已存储的结果匹配时，构建系统会重放该结果，而不是重新运行该任务。这称为缓存命中。

构建缓存默认处于关闭状态。你可以为某个包、所有包或单次构建开启它。缓存只适用于 Swift Build 构建系统，而它正是默认的构建系统。如果你使用 `--build-system native` 进行构建，SwiftPM 会忽略缓存设置并打印一条警告。

### 选择配置范围

你可以通过三种方式配置构建缓存：

- 使用 <doc:PackageBuildCacheConfigure> 命令和 `--global` 选项设置全局配置。全局配置会影响 SwiftPM 运行的所有构建。
- 使用 <doc:PackageBuildCacheConfigure> 命令设置包本地配置。包本地配置会影响该包的所有构建，并覆盖全局选项。
- 使用命令行选项设置单次构建配置。这些选项只影响单次构建，并覆盖包本地选项和全局选项。

SwiftPM 会针对每项设置合并各个范围的配置。例如，你可以在全局开启缓存，同时为某个包单独设置不同的缓存路径。

要查看将应用于下一次构建的设置，请运行 <doc:PackageBuildCacheGetConfiguration>。要移除已存储的设置，请运行 <doc:PackageBuildCacheResetConfiguration>。添加 `--global` 选项可以移除全局设置，而不是包本地设置。

### 开启构建缓存

当你需要重复构建相同的代码时，请开启缓存。常见情况包括切换分支、构建多个工作树以及运行干净的 CI 构建。

要为当前包开启缓存：

1. 运行 `swift package build-cache configure --enable-caching`。添加 `--global` 可以为所有包开启缓存。
2. 照常构建，例如使用 `swift build`。
3. 使用 <doc:PackageBuildCacheGetConfiguration> 确认设置。输出的第一行为 `build cache: enabled`。其余各行显示所应用的缓存路径、大小上限、诊断备注和前缀映射设置。

要再次关闭缓存，请运行 `swift package build-cache configure --disable-caching`。

要为单次构建开启缓存，请向 <doc:SwiftBuild>、<doc:SwiftTest> 或 <doc:SwiftRun> 传入 `--enable-build-caching`。传入 `--disable-build-caching` 可以为单次构建关闭缓存。

### 在不同检出之间共享结果

每个 Git 工作树和每个 CI 检出都位于不同的路径。编译器命令行中包含文件路径，而 SwiftPM 会根据这些命令行推导出缓存键。前缀映射会规范化这些路径，使位于不同位置的包副本能够共享缓存结果。

只要你开启了缓存，SwiftPM 就会开启前缀映射。要关闭它，请运行 `swift package build-cache configure --disable-prefix-mapping`。要重新开启，请运行 `swift package build-cache configure --enable-prefix-mapping`。

对于单次构建，请传入 `--disable-build-cache-prefix-mapping` 或 `--enable-build-cache-prefix-mapping`。

### 选择缓存的存放位置

默认情况下，SwiftPM 会将缓存保存在其共享缓存目录下的 `build-cache` 子目录中。要查看确切位置，请运行 <doc:PackageBuildCacheInfo>。

> Warning: `swift package build-cache clean` 会删除整个缓存目录。不要让缓存指向存放其他文件的目录。

要更改缓存路径：

1. 运行 `swift package build-cache configure --path /path/to/cache`。请指定绝对路径。添加 `--global` 可以将该路径应用于所有包。
2. 使用 <doc:PackageBuildCacheGetConfiguration> 检查结果。`path:` 行会显示该位置。

对于单次构建，请传入 `--build-cache-path /path/to/cache`。

要查看缓存的大小，请运行 <doc:PackageBuildCacheInfo>。它会打印缓存路径及其在磁盘上占用的大小。

要删除缓存，请运行 <doc:PackageBuildCacheClean>。

<doc:PackageClean> 命令与此无关。它会删除包的构建产物。

### 限制缓存大小

无限增长的缓存可能会占满你的磁盘。当缓存超过其大小上限时，构建会清理部分条目，使缓存回到上限以内。如果你没有设置上限，缓存最多可以使用一半的可用磁盘空间。

可以将上限设置为绝对大小，也可以设置为可用磁盘空间的百分比：
```bash
swift package build-cache configure --size-limit 50G
swift package build-cache configure --size-limit 10%
```
百分比必须介于 `0` 和 `100` 之间。添加 `--global` 可以将该上限应用于所有包。对于单次构建，请传入 `--build-cache-size-limit 50G`。

### 找出构建未命中缓存的原因

如果某次使用缓存的构建比预期慢，可能是某些任务出现了意外的缓存未命中。使用诊断备注可以在构建日志中报告缓存的命中和未命中情况。

要查看这些备注：

1. 运行 `swift package build-cache configure --enable-diagnostic-remarks` 开启备注。对于单次构建，则改为传入 `--enable-build-cache-diagnostic-remarks`。
2. 使用 `--verbose` 运行构建。默认输出中不会显示这些备注。
3. 在构建日志中搜索提及缓存命中或未命中的行。

当任务未命中缓存时，日志会显示 SwiftPM 查找的键：
```text
info: local cache miss for key: 0~rgEvRQ4NHKTB9UMArAI-Tp8Zoqshp2QC-54Fkass0Vhz...
info: replay cache miss
```
当任务命中缓存时，日志会显示构建重放了已存储的结果：
```text
info: replay cache hit
```
要在跟踪记录中记录缓存键，还需要传入 `--trace-events-file` 并指定路径。这样跟踪记录中就会包含每个任务的缓存键、计算该键的组件以及缓存位置。如果同一个任务在两次构建中的键不同，说明它的某个输入发生了变化。

要关闭备注，请运行 `swift package build-cache configure --disable-diagnostic-remarks`。

### 在持续集成中使用缓存

CI 构建通常从干净的检出开始，因此构建目录中没有可以复用的内容。

要在 CI 构建中使用缓存：

1. 在构建命令中使用 `--enable-build-caching` 开启缓存。
2. 将 `--build-cache-path` 设置为 CI 系统会在多次运行之间保存和恢复的目录。
3. 设置 `--build-cache-size-limit`，使保存的缓存保持在可控的大小。

> Important: 任何能够修改缓存的人都可以更改你的编译器输出。在共享的 CI 机器上，请限制对缓存目录的写入权限。

例如：
```bash
swift build --enable-build-caching \
  --build-cache-path /path/to/saved/cache \
  --build-cache-size-limit 20G
```
关于在 CI 中运行 SwiftPM 的更多信息，请参阅 <doc:ContinuousIntegration>。

### 查阅单次构建选项

单次构建选项只适用于一次调用，并会覆盖包本地设置和全局设置。可以向 <doc:SwiftBuild>、<doc:SwiftTest> 或 <doc:SwiftRun> 传入以下选项：

- term 缓存：开启或关闭构建缓存。传入 `--enable-build-caching` 或 `--disable-build-caching`。
- term 前缀映射：在位于不同路径的包副本之间共享缓存结果。传入 `--enable-build-cache-prefix-mapping` 或 `--disable-build-cache-prefix-mapping`。
- term 缓存路径：设置缓存位置。传入 `--build-cache-path <path>`。
- term 大小上限：限制缓存大小。传入 `--build-cache-size-limit <limit>`。
- term 诊断备注：在构建日志中报告缓存的命中和未命中情况。传入 `--enable-build-cache-diagnostic-remarks` 或 `--disable-build-cache-diagnostic-remarks`。

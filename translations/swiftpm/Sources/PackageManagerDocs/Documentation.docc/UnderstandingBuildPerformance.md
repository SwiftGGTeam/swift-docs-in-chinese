# 了解构建性能

使用 SwiftPM 调查并诊断包构建性能方面的问题。

## 概述

构建性能是影响开发者生产力的重要因素。全新构建的性能主要取决于构建一个包需要完成多少工作，以及这些工作能在多大程度上并行执行；而增量构建的性能还取决于某个增量修改会让构建中的多少部分失效。在分析一个包的构建性能时，往往很难判断构建工具和包配置是如何影响这些因素的，以及哪里存在改进的机会。SwiftPM 提供了一些工具，帮助用户深入了解构建性能，从而在优化构建时间或调试构建性能问题时做出更明智的决策。

## Trace Events 输出

SwiftPM 支持通过 `--trace-events-file <path>` 选项输出 Trace Events 格式的跟踪文件，任何会执行构建的命令都可以传入该选项。生成的跟踪文件包含构建期间运行的每个任务的计时信息，展示了哪些任务比其他任务运行得更快或更慢，以及哪些任务是并行运行的。在优化全新构建以提高并行度、找出关键路径上开销较大的工作，或者在做出某个修改后找出增量构建中运行的全部任务时，这些信息都非常有帮助。包括 Chrome 的 `about://tracing` 功能在内的许多工具都支持将这种格式的跟踪文件可视化。

## 任务回溯

在调试增量构建性能问题时，不仅要了解已运行任务的性能，还要了解它们为什么需要重新运行。任务回溯会列举导致某个任务失效的一系列步骤，让你更容易找出配置不一致、不确定性以及其他导致增量重新构建开销意外变大的常见原因。

要启用任务回溯，请向任何会执行构建的 SwiftPM 子命令传入 `--enable-task-backtraces`。该标志必须与 `--trace-events-file`（将回溯信息包含在构建跟踪文件中）或 `--verbose`/`--very-verbose`（将回溯信息包含在文本形式的构建输出中）之一搭配使用，也可以同时搭配两者。

下面是对 SwiftPM 自身进行增量构建时的一个回溯示例。它说明了在修改了该包 `Basics` 模块中的 `URL.swift` 之后，为什么 `swift-build` 可执行文件在增量构建中被重新链接：

```
#0: an input of 'Link swift-build (arm64)' changed
#1: the task producing file '.../swiftpm/.build/out/Products/Debug/Basics.o' ran
#2: an input of 'Link Basics.o (arm64)' changed
#3: the task producing file '.../swiftpm/.build/out/Intermediates.noindex/SwiftPM.build/Debug/Basics-t.build/Objects-normal/arm64/URL.o' ran
#4: an input of 'Compile Basics (arm64)' changed
#5: file '.../swiftpm/Sources/Basics/URL.swift' changed
```

回溯的第一行描述了链接任务需要运行的最直接原因：它的某个输入发生了变化。从这里开始，可以自上而下地阅读回溯，了解将这次变化与最初的变化（即用户对 `URL.swift` 的修改）联系起来的完整事件链。在这个例子中，对 `URL.swift` 的修改意味着它需要重新编译，这又使对应的目标文件失效，进而使 `Basics` target 的链接失效，最终使最终可执行文件的链接失效。

除了诊断输入文件的变化之外，任务回溯还可以表明某个任务在增量构建中需要运行的其他原因：
* 它的参数、工作目录或环境发生了变化
* 它的某个输出在构建之外被删除或修改
* 上一次构建在该任务运行之前失败或被取消

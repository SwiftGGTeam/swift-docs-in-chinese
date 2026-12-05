# 即将推出的语言特性

<!-- This file is auto-generated via `swift swift/utils/generate-doc-index.swift` -->

即将推出的语言特性用于启用新的（但可能破坏源代码兼容性的）功能，这些功能将在即将推出的语言模式中默认启用。


## 概述

即将推出的语言特性允许你渐进式地采用那些原本只在新语言模式下才可用的语言特性，而无需完全迁移到该模式。可以在命令行中使用 `-enable-upcoming-feature <feature>` 来启用它们。

一些即将推出的特性还有一个额外的“迁移”模式，在该模式下，编译器会发出带有修复建议的警告，帮助你迁移到该模式。可以使用 `-enable-upcoming-feature <feature>:migrate` 来启用它。

## Topics
- <doc:existential-any>
- <doc:member-import-visibility>
- <doc:nonisolated-nonsending-by-default>

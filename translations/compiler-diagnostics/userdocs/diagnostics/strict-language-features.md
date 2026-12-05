# 严格的语言特性启用检查（StrictLanguageFeatures）

针对 `-enable-upcoming-feature` 或 `enable-experimental-feature` 中无法识别的特性名称发出的警告。


## 概述

默认情况下，如果通过 `-enable-upcoming-feature` 或 `-enable-experimental-feature` 标志指定了无法识别的特性名称，编译器会忽略它而不发出诊断，因为有些项目必须同时兼容多个版本的语言和工具链。然而，这可能导致特性被错误地指定。如果想改为诊断这些情况，请启用 `StrictLanguageFeatures`。

# OSLog 模块（OSLog）

`OSLog` 模块定义了与 Swift 编译器集成的日志记录功能。这个模块由平台供应商提供，并与系统日志记录功能集成。Swift 的 `OSLog` 模块应当提供一个模块作用域的变量声明，用来指定日志字符串应当被输出到哪个段（section）中。例如：

## 概述

```swift
let osLogStringSectionName = "__TEXT,__logstrings"
```

`osLogStringSectionName` 的初始值必须是一个字符串字面量。
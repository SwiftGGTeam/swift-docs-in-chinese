# 创建模块映射

为系统库 target、预编译库或 C 语言 target 定义如何将 C 和 C++ 头文件暴露给 Swift。

## 概述

模块映射在 C 和 C++ 库与 Swift 代码之间架起桥梁。它们定义了 Clang 模块系统如何组织头文件，以便 Swift 能够导入它们。当你封装一个 C 库以便在 Swift 包管理器中使用时，你需要创建一个描述该库公共接口的模块映射。

在以下情况下创建模块映射：

- 为 Swift 包管理器封装 C 或 C++ 库。
- 定义引用预装库的系统库 target。
- 将二进制库打包到 artifact bundle 中。
- 需要控制 Swift 可以导入哪些头文件。

当 Swift 包管理器找到你的模块映射时，它会自动配置构建系统：

- 将模块映射添加到编译器搜索路径中。
- 配置头文件包含目录。
- 链接模块映射中指定的二进制库。
- 从 artifact bundle 中选择特定于平台的变体。

你无需手动配置编译器标志或搜索路径。

本文介绍如何为你要封装的库创建模块映射。完整的语法细节请参阅 <doc:ModuleMapReference>。要诊断导入失败和编译错误，请参阅 <doc:DebuggingModuleMaps>。

### 创建基本的模块映射

为了演示如何创建模块映射，本示例从一个只暴露单个头文件的简单模块映射开始。

在库的 include 目录中创建一个名为 `module.modulemap` 的文件：

```
module MyLibrary {
    header "MyLibrary.h"
    export *
}
```

这个模块映射定义了一个名为 `MyLibrary` 的模块，它包含一个头文件。`export *` 指令让导入该模块的代码可以使用头文件中的所有符号。

#### 为头文件使用相对路径

指定相对于模块映射文件所在位置的头文件路径。如果你的模块映射位于 `include/module.modulemap`，那么头文件指令 `header "MyLibrary.h"` 会查找 `include/MyLibrary.h`。

引用头文件时，不要使用绝对路径或父目录引用（`../`）。相对路径可以确保你的模块映射在不同的系统和构建配置中都能正常工作。

#### 让模块名称与 artifact 匹配

模块映射中的模块名称必须与 Swift 包管理器中的 artifact 名称一致。如果你的 Package.swift 定义了一个名为 `MyLibrary` 的二进制 target，那么你的模块映射必须声明 `module MyLibrary`。

在 Swift 中使用模块映射所暴露的函数时，需要通过 `import` 来访问它们。对于上面的示例，使用下面的代码来访问你在模块映射中暴露的 C 函数：

```swift
import MyLibrary
```

### 为 C++ 创建模块映射

C++ 库需要一条额外的指令来启用 C++ 语言支持。请在模块映射中添加 `requires cplusplus` 指令：

```
module MyCppLibrary {
    header "MyCppLibrary.h"
    requires cplusplus
    export *
}
```

如果没有这条指令，编译器会将头文件视为 C 代码，并在遇到 C++ 语法时产生错误。

你可以要求使用特定的 C++ 标准版本：

```
module ModernCppLibrary {
    header "ModernCppLibrary.h"
    requires cplusplus11
    export *
}
```

对于 C++11 或更高版本，使用 `cplusplus11`。如果构建没有启用所要求的 C++ 标准，编译器会拒绝该模块。

### 使用伞头文件组织多个头文件

当你的库有多个头文件时，使用一个伞头文件（umbrella header）将它们全部包含进来。

创建一个包含其他头文件的主头文件：

```c
// MyLibrary.h
#ifndef MYLIBRARY_H
#define MYLIBRARY_H

#include "Core.h"
#include "Utils.h"
#include "Types.h"

#endif
```

然后在模块映射中使用 `umbrella header` 指令引用它：

```
module MyLibrary {
    umbrella header "MyLibrary.h"
    export *
}
```

伞头文件模式在拥有多个公共头文件的库中很常见。它为所有功能提供了单一的包含入口，并清晰地定义了公共 API。

### 标记系统库

<!-- REVIEWER QUESTION - Is this commonly used, or should we leave this to reference content? -->

封装系统库（系统内置或预装的库）时，请添加 `[system]` 属性：

```
module SystemLib [system] {
    header "systemlib.h"
    link "systemlib"
    export *
}
```

`[system]` 属性可以确保本地构建与客户端构建之间的行为一致。它会影响 Swift 导入某些 Objective-C 类型的方式，尤其是 `NSUInteger`：对于系统模块，它映射为 `Int`；对于非系统模块，它映射为 `UInt`。

<!-- REVIEWER QUESTION - Is this section relevant outside of Apple exposing internal libraries? -->

### 链接二进制库

<!-- REVIEWER QUESTION - Is this commonly used, or should we leave this to reference content? -->

使用 `link` 指令指定链接器应包含的库：

```
module ZLib [system] {
    header "zlib.h"
    link "z"
    export *
}
```

Swift 包管理器会自动将这些信息传递给链接器。指定库名称时不要带 `lib` 前缀或文件扩展名。例如，对于 `libz.a` 或 `libz.dylib`，写作 `"z"`。

<!-- REVIEWER QUESTION - keep the example that shows dylib or drop it? -->

### 为系统库 target 添加模块映射

当你封装一个需要用户在系统上单独安装的库时，请创建一个系统库 target。暴露系统库的常见惯例是在库名称前加上前缀 `C`。这样你就可以用该 C 库的名称创建一个 Swift 模块，提供更符合 Swift 习惯的接口。

#### 创建 target 目录

在包的根目录中为系统库 target 创建一个目录：

```bash
mkdir -p SystemLibraries/CSystemLib
```

#### 创建模块映射文件

在 target 目录中添加一个 `module.modulemap` 文件：

```
module CSystemLib [system] {
    header "shim.h"
    link "systemlib"
    export *
}
```

#### 创建垫片头文件

添加一个垫片（shim）头文件，用来包含实际的系统头文件：

```c
// shim.h
#include <systemlib.h>
```

垫片头文件让编译器可以通过搜索路径找到实际的头文件，从而避免使用会破坏可移植性的硬编码绝对路径。

#### 声明 target

在 Package.swift 中添加一个系统库 target：

```swift
.systemLibrary(
    name: "CSystemLib",
    pkgConfig: "systemlib",
    providers: [
        .apt(["libsystemlib-dev"]),
        .brew(["systemlib"])
    ]
)
```

构建你的包的用户需要先安装该库。包管理器使用 `pkg-config` 来定位该库并配置搜索路径。

## Topics

- <doc:ModuleMapReference>
- <doc:DebuggingModuleMaps>

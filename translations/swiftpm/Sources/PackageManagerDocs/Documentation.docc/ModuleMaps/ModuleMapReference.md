# 模块映射语法参考

关于模块映射指令、属性及语法的参考，用于定义 C 和 C++ 模块接口。

## 概述

模块映射使用一种领域特定语言来描述如何将 C、Objective-C 和 C++ 头文件组织成模块。本参考记录了模块映射声明的语法和语义。

关于创建模块映射的说明，请参阅 <doc:ModuleMaps>。关于模块映射的故障排除和测试，请参阅 <doc:DebuggingModuleMaps>。

[Clang 模块文档](https://clang.llvm.org/docs/Modules.html) 是模块映射的官方规范。下面的内容针对 Swift 的常见使用场景对该参考进行了概括。

## 模块声明

模块声明定义一个具名模块，并指定它的内容。

### 基本语法

```
module ModuleName {
    declarations
}
```

模块名称必须是有效的标识符。它可以包含字母、数字和下划线，但不能以数字开头。模块名称必须与 Swift 包管理器中的产品或 target 名称一致。

### 框架模块

<!-- REVIEWER QUESTION - Is this section relevant outside of Apple? -->

框架模块为 macOS 和 iOS 框架使用一种专门的语法：

```
framework module FrameworkName {
    umbrella header "FrameworkName.h"
    export *
    module * { export * }
}
```

`framework` 关键字表示该模块代表一个框架包（framework bundle）。`module * { export * }` 模式会自动为所有头文件创建并导出子模块。

### 显式子模块

子模块将一个模块划分为更小的单元：

```
module ParentModule {
    explicit module SubmoduleA {
        header "SubA.h"
        export *
    }

    explicit module SubmoduleB {
        header "SubB.h"
        export *
    }
}
```

`explicit` 关键字要求客户端显式导入该子模块。代码通过 `import ParentModule.SubmoduleA` 导入显式子模块。

如果没有 `explicit` 关键字，子模块会在导入父模块时被自动导入。

### 头文件声明

头文件声明指定哪些头文件属于某个模块。

#### header

在模块中包含一个头文件：

```
header "HeaderName.h"
```

路径是相对于模块映射文件所在位置的。编译器会解析该头文件，并在导入模块时使其中的声明可用。

<!-- REVIEWER QUESTION - Examples all seem to line up with a single header import, but it looks like you *could* list more than one, assuming there weren't overlaps or such. What are the actual constraints on importing multiple different headers in your library exposes more than one? -->

#### umbrella header

包含一个头文件，该头文件本身包含了所有其他公共头文件：

```
umbrella header "ModuleName.h"
```

伞头文件为模块的所有功能提供单一入口。该头文件通常使用 `#include` 指令包含所有其他公共头文件。

#### private header

包含一个仅在模块实现内部可见的头文件：

```
private header "InternalAPI.h"
```

私有头文件对导入该模块的客户端不可见。请将私有头文件用于模块内其他文件需要访问的实现细节。

#### textual header

包含一个以文本方式引入、而不是作为模块的一部分进行编译的头文件：

```
textual header "Macros.h"
```

文本头文件通常用于只包含宏的头文件，或者无法单独解析的头文件。编译器会将该头文件的内容直接包含到每个翻译单元中，而不是将其作为模块的一部分进行预编译。

#### exclude header

从伞头文件中显式排除某个头文件：

```
umbrella header "Module.h"
exclude header "Internal.h"
```

当你使用的伞头文件包含了你不希望出现在模块中的文件时，使用 `exclude header` 来排除特定的头文件。

#### umbrella directory

包含某个目录中的所有头文件：

```
umbrella "include"
```

编译器会包含在指定目录及其子目录中找到的所有头文件。这种方式不如伞头文件常见，因为它对哪些头文件是公共的控制较弱。

### 导出声明

导出声明控制哪些模块会被重新导出给客户端。

#### export *

重新导出所有被导入的模块：

```
export *
```

当客户端导入你的模块时，他们也能看到你的模块所导入的模块中的声明。这是 C 库最常见的导出模式。

#### 选择性导出

重新导出特定的模块：

```
module MyModule {
    header "MyModule.h"
    export Foundation
    export Darwin
}
```

只有指定的模块对客户端可见。已导入但未导出的模块仍然是私有的实现细节。

### 链接声明

链接声明指定链接器应包含的库。

#### 基本语法

```
link "libraryname"
```

指定库名称时不要带 `lib` 前缀或文件扩展名。例如，对于 `libz.a` 或 `libz.dylib`，使用 `link "z"`。

构建系统会自动将这些信息传递给链接器。

#### 框架链接

<!-- REVIEWER QUESTION - Is this section relevant outside of Apple? -->

对于 macOS 和 iOS 框架：

```
link framework "FrameworkName"
```

这会告诉链接器链接指定的框架。

### 要求

要求（requirement）指定了模块可用所必须满足的条件。

#### 语言要求

- term cplusplus: 要求支持 C++ 语言
- term cplusplus11: 要求 C++11 或更高版本
- term cplusplus14: 要求 C++14 或更高版本
- term cplusplus17: 要求 C++17 或更高版本
- term cplusplus20: 要求 C++20 或更高版本
- term objc: 要求支持 Objective-C 语言
- term opencl: 要求支持 OpenCL

示例：

```
module CppLibrary {
    header "CppLibrary.h"
    requires cplusplus11
    export *
}
```

如果构建不满足这些要求，编译器会拒绝该模块。

#### 特性要求

- term blocks: 要求支持 block（闭包）
- term gnuinlineasm: 要求支持 GNU 内联汇编

使用取反运算符来排除特性：

```
requires !gnuinlineasm
```

#### 组合多个要求

使用逗号组合多个要求：

```
requires cplusplus, !blocks
```

只有满足所有要求，模块才可用。

### 模块属性

属性会修改模块的行为和语义。

#### [system]

<!-- REVIEWER QUESTION - Is this section relevant outside of Apple? -->

将一个模块标记为系统模块：

```
module SystemLibrary [system] {
    header "system.h"
    export *
}
```

系统模块会受到特殊对待：

- 系统头文件中的编译器警告会被抑制
- Swift 会以不同的方式导入某些 Objective-C 类型（`NSUInteger` 会变成 `Int` 而不是 `UInt`）
- 该属性可以确保本地构建与客户端构建之间的行为一致

请为 SDK 提供的库和系统头文件使用 `[system]`。

#### [extern_c]

为 C++ 代码表明使用 C 链接方式：

```
module [extern_c] CLibrary {
    header "clib.h"
    export *
}
```

这在 C++ 上下文中封装 C 库时非常有用。

#### [no_undeclared_includes]

防止隐式包含头文件：

```
module StrictModule [no_undeclared_includes] {
    header "StrictModule.h"
    export *
}
```

客户端必须显式导入它们使用的所有模块。这使依赖关系变得明确，并防止意外依赖于传递性包含。

### 配置宏

配置宏允许根据预处理器定义生成不同的模块变体。

#### config_macros

声明会影响模块接口的宏：

```
module ConfigurableModule {
    header "ConfigurableModule.h"
    config_macros exhaustive DEBUG_MODE, FEATURE_X
    export *
}
```

`exhaustive` 关键字列出了所有会影响模块 API 的宏。编译器会为不同的宏组合创建各自独立的模块变体。

如果没有声明配置宏，编译器会假定模块的接口与预处理器状态无关。

### 冲突声明

冲突声明指定互不兼容的模块。

#### conflict

声明一个模块与另一个模块冲突：

```
module NewModule {
    header "NewModule.h"
    conflict OldModule, "Use NewModule instead"
    export *
}
```

如果两个模块在同一个翻译单元中被导入，编译器会产生一个错误。错误消息会解释这些模块为什么冲突，以及应该改为如何做。

### 外部模块

外部模块引用其他文件中的模块映射。

#### extern module

引用在另一个模块映射中定义的模块：

```
extern module ExternalModule "path/to/other.modulemap"
```

这让你可以将大型模块层级结构组织到多个文件中。路径是相对于当前模块映射文件的。

### use 声明

use 声明指定模块之间的依赖关系。

#### use

声明一个模块依赖另一个模块：

```
module DependentModule {
    header "DependentModule.h"
    use Foundation
    export *
}
```

这只是说明性的信息，有助于记录模块之间的依赖关系。大多数模块映射都不需要显式的 `use` 声明。

## 完整语法示例

一个展示多种特性的综合模块映射：

```
module CompleteExample [system] {
    // Main module
    umbrella header "CompleteExample.h"
    export *

    // Configuration
    config_macros exhaustive DEBUG, LOGGING_ENABLED

    // Linking
    link "example"

    // Requirements
    requires !gnuinlineasm

    // Explicit submodule
    explicit module Utilities {
        header "Utilities.h"
        export *
    }

    // Private implementation submodule
    explicit module Private {
        private header "CompleteExample_Private.h"
        export *
    }

    // C++ submodule
    explicit module CPP {
        header "CompleteExample_CPP.hpp"
        requires cplusplus11
        export *
    }
}

// Backward compatibility module
module CompleteExampleOld {
    header "CompleteExample_Old.h"
    conflict CompleteExample, "Use CompleteExample instead of CompleteExampleOld"
    export *
}
```

## 模块映射文件命名

模块映射文件必须遵循特定的命名约定：

- term module.modulemap: 标准的公共模块映射
- term module.private.modulemap: 用于实现细节的私有模块映射

Swift 包管理器默认查找 `module.modulemap`。

### 系统库封装

```
module SystemLib [system] {
    header "shim.h"
    link "systemlib"
    export *
}
```

垫片头文件包含了实际的系统头文件，使编译器可以通过搜索路径找到它。

### C++ 库

```
module CppLib {
    header "CppLib.hpp"
    requires cplusplus11
    export *
}
```

`requires cplusplus11` 指令确保该模块只在 C++11 或更高版本的模式下可用。

### 带有子模块的框架

```
framework module MyFramework {
    umbrella header "MyFramework.h"
    export *
    module * { export * }

    explicit module Private {
        private header "MyFramework_Private.h"
        export *
    }
}
```

公共头文件会被自动模块化，而私有头文件则需要显式导入。

### 多个库

```
module CompositeLib {
    module Core {
        header "Core.h"
        link "core"
        export *
    }

    module Utils {
        header "Utils.h"
        link "utils"
        export *
    }
}
```

每个子模块都可以链接到自己的库。

## 诊断指令

模块映射不支持 `#if` 或 `#ifdef` 这样的预处理器指令。模块映射中的所有内容始终有效。

要处理特定于平台的头文件，可以为每个平台使用单独的模块映射，或者使用要求：

```
module CrossPlatform {
    // Common headers
    header "Common.h"

    // Platform-specific via requirements
    module Darwin {
        requires objc
        header "Darwin.h"
        export *
    }

    export *
}
```

## 模块映射解析

编译器在解析模块映射时遵循以下特点：

- 注释使用 C++ 风格（`//`）或 C 风格（`/* */`）。
- 标识符遵循 C 的命名规则（字母、数字、下划线）。
- 字符串字面量使用双引号。
- 字符串字面量中的路径是相对于模块映射文件的。
- 字符串字面量之外的空白字符没有意义。
- 模块映射文件必须是有效的 UTF-8。

## 限制与约束

模块映射有以下几项限制：

- 模块名称不能包含句点（请改用子模块）。
- 头文件路径必须是相对于模块映射文件的。
- 不支持模块之间的循环依赖。
- 模块映射中不支持条件编译指令。
- 模块映射假定头文件格式正确，并且可以被单独解析。

## 与 Swift 包管理器集成

Swift 包管理器使用模块映射在 C 和 C++ 库之间架起桥梁：

- artifact bundle 中的 `moduleMapPath` 字段指定模块映射的位置。完整的 `info.json` 结构请参阅 <doc:ArtifactBundleReference>。
- 系统库 target 将模块映射放在 target 目录中。
- 构建系统会自动添加 `-fmodule-map-file=` 标志。
- 模块名称必须与二进制 target 或系统库 target 的名称一致。

关于创建模块映射的说明，请参阅 <doc:ModuleMaps>。

## 最佳实践

编写模块映射时，请遵循以下实践：

- 为 SDK 和系统库模块使用 `[system]`。
- 为任何 C++ 代码指定 `requires cplusplus`。
- 为包含多个头文件的库使用伞头文件。
- 保持模块名称简单且具有描述性。
- 让模块名称与 artifact 名称完全一致。
- 所有头文件引用都使用相对路径。
- 使用 `exhaustive` 记录配置宏。
- 在所有目标平台上测试模块映射。
- 为可选功能使用显式子模块。
- 保持模块映射精简且重点明确。

## See Also

- [Clang 模块文档](https://clang.llvm.org/docs/Modules.html)
- <doc:DebuggingModuleMaps>

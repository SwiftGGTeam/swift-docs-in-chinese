# 创建 C 语言 target

在 Swift 包中将 C 语言代码作为 target 包含进来。

## 概述

C 语言 target 的结构与 Swift target 类似，只是额外多了一个用于存放公共头文件的目录，通常命名为 `include`。如果你使用 `include` 以外的目录来存放公共头文件，请通过 [target](https://developer.apple.com/cn/documentation/packagedescription/target) 的 [publicHeadersPath 参数](https://developer.apple.com/cn/documentation/packagedescription/target/publicheaderspath)来声明它。

对于可执行 target，Swift 包管理器只允许存在一个有效的 C 语言 main 文件。例如，在同一个 target 中同时包含 `main.c` 和 `main.cpp` 是无效的。

### 将 C 函数公开给 Swift

在以下情况下，Swift 包管理器会自动为每个 C 语言库 target 生成模块映射：

* 如果 `include/Foo/Foo.h` 存在，`Foo` 是 include 目录下唯一的目录，并且 include 目录中不包含任何头文件，那么 Swift 包管理器会使用 `include/Foo/Foo.h` 作为伞头文件（umbrella header）。

* 如果 `include/Foo.h` 存在，并且 `include` 中不包含其他子目录，那么 Swift 包管理器会使用 `include/Foo.h` 作为模块映射的伞头文件。

* 否则，Swift 包管理器会将 `include` 目录用作伞目录（umbrella directory）；其下的所有头文件都会被包含在模块中。

如果 `include` 的布局比较复杂，或者头文件与模块不兼容，请在 `include` 目录中提供一个 `module.modulemap`。

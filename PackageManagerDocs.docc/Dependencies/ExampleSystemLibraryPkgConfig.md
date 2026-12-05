# 使用 pkg-config 依赖系统库的 Swift 包示例

创建一个将 libgit2 用作系统库依赖的命令行可执行包。

## 概述

下面的示例将逐步演示如何创建一个依赖 [libgit2](https://github.com/libgit2/libgit2) 的二进制可执行文件。

### 设置包

创建一个名为 `example` 的目录，并将其初始化为一个构建可执行文件的包：

```bash
$ mkdir example
$ cd example
example$ swift package init --type executable
```

编辑 `Sources/example/main.swift`，使其包含以下代码：

```swift
import Clibgit

let options = git_repository_init_options()
print(options)
```

### 添加系统库 target

在 `Package.swift` 中添加一个 `systemLibrary` target，它使用 `pkgConfig` 参数来查找库的位置。

```swift
// swift-tools-version:6.1
import PackageDescription

let package = Package(
    name: "example",
    targets: [
        .systemLibrary(
            name: "Clibgit",
            pkgConfig: "libgit2",
            providers: [
                .brew(["libgit2"]),
                .apt(["libgit2-dev"])
            ]
        )
    ]
)

```

上面的示例指定了两个 `providers`，Swift 包管理器可以在需要时使用它们来安装该依赖。

> Note: 对于仅支持 Windows 的包，应省略 `pkgConfig`，因为通常无法使用 `pkg-config`。如果你不能或不想使用 `pkgConfig` 参数，可以改为在构建包时，在命令行中使用 `-L` 标志传入包含该库的目录路径。
> 
> ```bash
> % swift build -Xlinker -L/usr/local/lib/
> ```

这个示例遵循 Swift 模块命名惯例：为模块加上前缀 `C`，库名的其余部分使用驼峰式命名。这样你就可以创建并使用另一个更直接地以该库命名的模块，在底层 C 函数之上提供符合 Swift 习惯的封装。

### 创建模块映射和本地头文件

在 `example` 项目中创建目录 `Sources/Clibgit`，并在该目录中添加一个 `module.modulemap`：

```
module Clibgit [system] {
  header "git2.h"
  link "git2"
  export *
}
```

在同一目录中，创建上面的模块映射所引用的头文件 `git2.h`：

```c
// git2.h
#pragma once
#include <git2.h>
```

> Tip: 尽量避免在模块映射中使用绝对系统路径来指定库所提供的 `git2.h` 头文件。这样做会破坏项目在使用不同文件系统布局、或将库安装到不同路径的机器之间的兼容性。

现在，`example` 目录的结构应如下所示：

```
.
├── Package.swift
└── Sources
    ├── Clibgit
    │   ├── git2.h
    │   └── module.modulemap
    └── main.swift
```

### 将系统库依赖添加到可执行 target

系统库 target 完整定义好之后，你就可以在其他 target 中将它用作依赖了。

例如，在 `Package.swift` 中：

```swift
// swift-tools-version:6.1
import PackageDescription

let package = Package(
    name: "example",
    targets: [
        .executableTarget(
            name: "example",
            dependencies: ["Clibgit"],
            path: "Sources"
        ),
        .systemLibrary(
            name: "Clibgit",
            pkgConfig: "libgit2",
            providers: [
                .brew(["libgit2"]),
                .apt(["libgit2-dev"])
            ]
        )
    ]
)

```

### 运行示例

现在，在 example 目录中运行命令 `swift run` 来创建并运行可执行文件：

```bash
% example swift run
Building for debugging...
[1/1] Write swift-version-3E695E30EE234B31.txt
Build of product 'example' complete! (0.10s)
git_repository_init_options(version: 0, flags: 0, mode: 0, workdir_path: nil, description: nil, template_path: nil, initial_head: nil, origin_url: nil)
```

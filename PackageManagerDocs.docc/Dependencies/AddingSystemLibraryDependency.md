# 添加对系统库的依赖

定义库的位置，并提供模块映射以将 C 头文件暴露给 Swift。

## 概述

你可以使用包管理器链接系统库，并在代码中将它们用作依赖。为此，请为你使用的每个系统库添加一个类型为 [systemLibrary](https://developer.apple.com/documentation/packagedescription/target/systemlibrary(name:path:pkgconfig:providers:)) 的 `target` 和一个 `module.modulemap`。

### 使用 pkg-config 提供头文件和链接器搜索路径

在类 Unix 系统上，Swift 包管理器可以使用 [pkgConfig](https://en.wikipedia.org/wiki/Pkg-config) 为编译器提供引入库头文件和链接二进制文件所需的路径。如果你的系统没有提供 pkgConfig，或者库没有包含包配置文件，你可以直接向 Swift 编译器提供这些选项。

`pkgConfig` 按名称查找库，这个名称就是你传给 systemLibrary target 的参数。下面两个示例展示了如何为 `libgit2` 手动查找该库的路径：

```bash
$ pkg-config --cflags libgit2
-I/opt/homebrew/Cellar/libgit2/1.9.0/include
```

要手动提供头文件的搜索路径，请将 `-Xcc -I/path/to/include/` 作为 `swift build` 的附加参数。要与上面 `pkgConfig` 的示例结果相匹配，附加的命令行选项应为：`-Xcc -I/opt/homebrew/Cellar/libgit2/1.9.0/include`

```bash
$ pkg-config --libs-only-L libgit2
-L/opt/homebrew/Cellar/libgit2/1.9.0/lib
```

要手动提供链接二进制文件的搜索路径，请将 `-Xlinker -L/path/to/include/` 作为 `swift build` 的附加参数。要与上面 `pkgConfig` 的示例结果相匹配，附加的命令行选项应为：`-Xlinker -L/opt/homebrew/Cellar/libgit2/1.9.0/lib`。

### 声明系统库

`systemLibrary` 定义会告诉 Swift 编译器在哪里找到 C 库。在类 Unix 系统上构建时，包管理器可以使用 `pkg-config` 查找库的安装位置。请为 `pkgConfig` 参数指定你要查找的 C 库的名称。如果希望在本地尚未安装该包时使用 Swift 包管理器来安装它，你可以指定一个或多个提供者（provider）。

下面的示例为 `libgit2` 库提供了一个声明，它在 macOS 上使用 homebrew、在基于 Debian 的 Linux 系统上使用 apt 来安装该库：

```swift
.systemLibrary(
    name: "Clibgit",
    pkgConfig: "libgit2",
    providers: [
        .brew(["libgit2"]),
        .apt(["libgit2-dev"])
    ]
)
```

### 编写模块映射

`module.modulemap` 文件声明了 C 库的头文件，以及要将其中哪些部分暴露为一个或多个可以在 Swift 代码中导入的 clang 模块。每个模块定义了：

- 要暴露的模块名称
- 要引用的一个或多个头文件
- 对 C 库名称的引用
- 一行或多行 export 语句，用于标识要暴露给 Swift 的内容

例如，下面的模块映射使用头文件 `git2.h`，链接到 `libgit2`，并将头文件 `git2.h` 中定义的所有函数暴露给 Swift：

```
module Clibgit [system] {
  header "git2.h"
  link "git2"
  export *
}
```

尽量引用位于同一目录下的头文件，或者使用本地路径，以获得最大的灵活性。你也可以使用绝对路径，但这会让声明更加脆弱，因为不同的系统会把系统库安装到各种不同的路径下。

> Note: 并不是所有的库都能轻松地转换成模块。你可能需要创建额外的垫片（shim）头文件，为 Swift 编译器提供完整编译和链接该库所需的引用。

关于模块映射结构的更多信息，请参阅 [LLVM](https://llvm.org/) 文档：[模块映射语言](https://clang.llvm.org/docs/Modules.html#module-map-language)。

#### 为来自系统库的模块标注版本

在创建模块映射时，请遵循系统打包者的惯例，在模块名称中包含版本信息。例如，Debian 中 `python3` 的包名为 `python3`。Debian 中没有单一的 python 包；系统打包者将其设计为可以与其他版本并行安装。基于这一点，在 Debian 系统上为 `python3` 推荐的模块映射名称是 `CPython3`。

#### 带有可选依赖的系统库

<!-- (heckj) I need to verify this is still the case for C libraries with optional dependencies - are distinct packages still needed? -->

要引用带有可选依赖的系统库，你需要再创建一个包来表示这个可选的库。

例如，库 `libarchive` 可选地依赖 `xz`，这意味着它可以在编译时加入 `xz` 支持，但这并不是必需的。要提供一个使用带 xz 的 libarchive 的包，请创建一个依赖 `CXz` 并提供 `CArchive` 的 `CArchive+CXz` 包。


<!--#### Packages That Provide Multiple Libraries-->
<!---->
<!--To use a system package that provides multiple libraries, such as `.so` and `.dylib` files, add all the libraries to the `module.modulemap` file. -->
<!---->
<!--```-->
<!--module CFoo [system] {-->
<!--    header "/usr/local/include/foo/foo.h"-->
<!--    link "foo"-->
<!--    export *-->
<!--}-->
<!---->
<!--module CFooBar [system] {-->
<!--    header "/usr/include/foo/bar.h"-->
<!--    link "foobar"-->
<!--    export *-->
<!--}-->
<!---->
<!--module CFooBaz [system] {-->
<!--    header "/usr/include/foo/baz.h"-->
<!--    link "foobaz"-->
<!--    export *-->
<!--}-->
<!--```-->
<!---->
<!--^^ refine this out into a full example, with code included form the headers to make it possible to follow it - and drop the FOO stuff!-->
<!---->
<!--In the above example `foobar` and `foobaz` link to `foo`. -->
<!--You don’t need to specify this information in the module map because the headers `foo/bar.h` and `foo/baz.h` both include `foo/foo.h`. -->
<!--It is very important however that those headers do include their dependent headers.-->
<!--Otherwise when the modules are imported into Swift the dependent modules are not imported automatically and you will receive link errors. -->
<!--If link errors occur for consumers of your package, the link errors can be especially difficult to debug.-->

## See Also

- <doc:ExampleSystemLibraryPkgConfig>

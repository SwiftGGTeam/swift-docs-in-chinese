# 依赖的已知路径上缺失模块（MissingModuleOnKnownPaths）

与缺失模块依赖的相关信息有关的注释。


## 概述

这个诊断组涵盖的注释用于显示某个缺失模块依赖的相关信息：编译器能够在已加载的 Swift 二进制模块中记录的某个搜索路径上找到该模块，但当前编译并没有指定这个搜索路径。

举一个可能出现的缺失模块诊断的例子：假设导入的模块 `Foo` 被解析为一个 Swift 二进制模块，该模块本身依赖于模块 `Bar`，并且在构建时使用了一个包含 `Bar` 的额外搜索路径；再假设导入 `Foo` 的客户端没有指定这个搜索路径：

```
import Foo
```

Swift 编译器会发出一个找不到模块的错误，以及一条注释，告知用户缺少包含 `Bar` 的搜索路径，这个搜索路径是在 `Foo` 的 Swift 二进制模块中序列化记录的：

```
error: Compilation search paths unable to resolve module dependency: 'Bar' [#MissingModuleOnKnownPaths]
note: 'Bar' can be found using a search path that was specified when building module 'Foo' ('<Search Path>'). This search path was not specified on the current compilation.
```

某些早期版本的 Swift 编译器会错误地从已加载的 Swift 二进制模块中继承搜索路径，并用它们来解析之后遇到的其他模块依赖。解析直接和传递模块依赖所需的所有搜索路径，都必须在会遇到这些依赖的编译器调用中显式指定。

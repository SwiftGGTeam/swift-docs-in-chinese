# 缺少模块版本（ModuleVersionMissing）

表示编译器无法解析 `#if canImport(<ModuleName>, _version: <version>)` 指令的警告，原因是找到的模块在构建时没有使用 `-user-module-version` 标志。


## 概述

开发者可以根据所导入的依赖模块的模块版本号，来有条件地决定源文件中哪些代码处于活动状态，例如：

```swift
import Dependency

#if canImport(Dependency, _version: 1.2)
// Use declarations introduced in version 1.2 of Dependency
#else
// ...
#endif
```

依赖的模块版本必须在编译该依赖模块的源代码时，通过传入 `-user-module-version` 标志来确定。如果构建依赖模块时没有指定 `-user-module-version` 标志，编译器就会警告它无法解析 `#if canImport` 指令：

```
warning: cannot find user version number for module 'Dependency'; version number ignored [#ModuleVersionMissing]
```

如果发出了这条诊断，`#if canImport` 指令会被隐式地求值为真。

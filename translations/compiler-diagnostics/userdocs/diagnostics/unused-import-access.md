# 未使用的导入访问级别（UnusedImportAccess）

## 概述

某个 `public` 或 `package` 导入没有在任何对应访问级别的声明中被引用。

`public import` 应当被 `public` 声明使用，或者被通过 `@inlinable` 等特性暴露给其他模块的函数体使用。`package import` 应当被 `package` 声明使用。如果被导入的模块没有在任何具有对应访问级别的声明中被引用，就可以降低该导入的访问级别，以避免暴露不必要的依赖。

要解决这个警告，可以降低该导入的访问级别；如果它完全没有被使用，也可以将其移除。如果模块是使用 `-enable-upcoming-feature InternalImportsByDefault` 构建的，可以省略访问级别，使该导入成为 `internal`。

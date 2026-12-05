# SPI 导入被忽略（SPIImportIgnored）

## 概述

某个模块通过 `@_spi` 导入，但由于该模块是从其公开接口加载的，而不是从二进制模块或私有接口加载的，因此这次导入不会暴露任何 SPI 符号。

只有当模块是从 `.swiftmodule` 二进制文件或 `.private.swiftinterface` 文件加载时，SPI 符号才可用。如果只有公开的 `.swiftinterface` 可用，导入上的 `@_spi` 特性将不起作用。

要解决这个警告，请确保被导入模块的二进制 `.swiftmodule` 或 `.private.swiftinterface` 位于搜索路径上；如果不需要访问 SPI，也可以从导入中移除 `@_spi` 特性。

# 不受支持的限定范围导入（UnsupportedScopedImport）

## 概述

在模块接口中使用了限定范围的导入（例如 `import func Foo.bar`），而这一用法目前尚不受支持。

模块接口（`.swiftinterface` 文件）记录了模块的公开 API，以便能够从源代码重新构建该模块。引用模块中特定声明的限定范围导入，目前还无法用模块接口格式表示；该导入仍会被记录下来，但不带限定范围的修饰。

要解决这个警告，请将限定范围的导入替换为普通的模块导入（例如使用 `import Foo` 而不是 `import func Foo.bar`）。

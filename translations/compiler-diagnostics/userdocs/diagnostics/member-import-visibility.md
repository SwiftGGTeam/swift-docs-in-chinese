# 成员导入可见性（MemberImportVisibility）

对使用了因其定义模块没有被直接导入而无法访问的成员的情况报错。


## 概述

在启用这项特性之前，如果某个成员声明在一个被传递导入的模块中，你也可以使用它。`MemberImportVisibility` 统一了成员的可见性规则，使其与顶层声明的规则一致，即只有直接导入的模块中所包含的成员才可见：

```swift
func getFileContents() throws -> String {
  // error: initializer 'init(contentsOfFile:)' is not available due to missing import of defining module 'Foundation'
  return try String(contentsOfFile: "example.txt")
}
```

要解决这个错误，请导入定义了该成员的模块。


## 迁移

```sh
-enable-upcoming-feature MemberImportVisibility:migrate
```

为 `MemberImportVisibility` 启用迁移后，会为缺失的模块（即声明了文件中所用成员、但没有被直接导入的模块）添加修复建议。


## See also

- [SE-0444：成员导入可见性](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0444-member-import-visibility.md)


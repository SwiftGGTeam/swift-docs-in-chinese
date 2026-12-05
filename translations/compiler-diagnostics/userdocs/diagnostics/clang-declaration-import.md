# 导入的 Clang 声明警告（ClangDeclarationImport）

涵盖所有与从 C、C++ 和 Obj-C 头文件导入到 Swift 中的格式不正确的 API 相关的警告。


## 概述

举一个可能出现的格式不正确 API 诊断的例子：假设某个 Clang 模块依赖中包含以下声明：

```
typedef int NotificationIdentifier
    __attribute__((swift_name("Notification.Identifier")))
```

如果找不到名为 `Notification` 的类型，Swift 编译器就会发出以下警告：

```
warning: imported declaration 'NotificationIdentifier' could not be mapped to 'Notification.Identifier’
```

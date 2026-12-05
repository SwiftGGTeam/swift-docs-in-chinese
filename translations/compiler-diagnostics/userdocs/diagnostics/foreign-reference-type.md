# 外部引用类型（ForeignReferenceType）

与从 C 和 C++ 导入的外部引用类型相关的警告。

## 概述

Swift 会将标注了 `SWIFT_SHARED_REFERENCE` 的 C 和 C++ 类型导入为*外部引用类型*（foreign reference type，FRT）。它们的内存管理方式与原生 Swift 类类似：编译器会自动插入对 retain 和 release 操作的调用，以维护 FRT 的引用计数。

当 Swift 程序调用一个返回 FRT 的外部函数时，编译器依靠所有权约定标注来判断是否需要代表 Swift 程序插入 retain 调用：

- `SWIFT_RETURNS_RETAINED` 表示 FRT 以拥有（owned）的对象形式返回（引用计数 +1）
- `SWIFT_RETURNS_UNRETAINED` 表示 FRT 以非拥有（unowned）的对象形式返回（引用计数 +0）

如果没有这些标注，编译器可能会生成多余或缺失 retain 调用的代码，从而导致内存泄漏和错误，因此它会发出以下警告：

```
warning: cannot infer ownership of foreign reference value returned by 'returnsFRT()'
```

## 修复警告

要处理这些警告，你应当给 C 或 C++ 函数声明添加合适的标注：

```cpp
// Returns a retained (+1) object
SWIFT_RETURNS_RETAINED MyFRT* createObject();

// Returns an unretained (+0) object
SWIFT_RETURNS_UNRETAINED MyFRT* getExistingObject();
```

Objective-C 和 Objective-C++ 方法也可以用类似的方式进行标注：

```objc
// Returns a retained (+1) object
- (MyFRT *)createObject SWIFT_RETURNS_RETAINED;

// Returns an unretained (+0) object
- (MyFRT *)getExistingObject SWIFT_RETURNS_UNRETAINED;
```

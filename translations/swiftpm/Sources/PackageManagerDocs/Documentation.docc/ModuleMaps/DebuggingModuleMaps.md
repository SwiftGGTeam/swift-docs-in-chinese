# 调试模块映射

在 Swift 无法导入你的 C 或 C++ 库时，诊断并解决问题。

## 概述

当你为 C 库创建模块映射时，编译错误或导入失败表明你的配置存在问题。本文介绍如何测试模块映射以及如何修复常见问题。

在以下情况下使用这些方法：

- Swift 找不到你的模块
- 头文件导入失败
- C++ 代码产生编译错误
- 你需要验证 Swift 包管理器是否正确配置了你的模块

## 测试模块映射

在分发模块之前，验证 Swift 能否导入它。

### 创建简单的导入测试

创建一个导入你的模块的 Swift 测试文件：

```swift
// test.swift
import MyLibrary

print("Module imported successfully")
```

构建该测试文件：

```bash
swiftc -I path/to/module/directory test.swift
```

如果模块映射有错误，编译器会生成诊断信息，指出问题所在。

### 验证构建配置

使用详细输出来验证 Swift 包管理器是否正确配置了你的模块：

```bash
swift build --verbose
```

在输出中查找以下编译器标志：

- 指向头文件目录的 `-I` 标志
- 指向模块映射的 `-fmodule-map-file=` 标志
- 用于二进制库的链接标志

## 解决常见问题

当 Swift 找不到你的模块或头文件时，请检查以下常见原因。

### 修复模块名称不匹配

验证模块映射中的模块名称是否与 artifact 名称或 target 名称一致。

如果 Swift 找不到你的模块，请验证：

- 模块映射中的模块名称与 artifact 名称或 target 名称完全一致。
- 模块映射文件的名称为 `module.modulemap`。
- `info.json` 中的 `moduleMapPath` 指向正确的文件。完整的 `info.json` 结构请参阅 <doc:ArtifactBundleReference>。
- 对于系统库，target 目录中包含模块映射。

### 定位缺失的头文件

当编译器报告缺少头文件时，验证头文件路径和文件位置。

如果编译器报告缺少某个头文件：

- 检查模块映射中的头文件路径是否是相对于模块映射文件的路径。
- 验证头文件确实存在于指定位置。
- 确保 `info.json` 中的 `headerPaths` 数组包含该目录。完整的 `info.json` 结构请参阅 <doc:ArtifactBundleReference>。

### 修复 C++ 编译错误

添加 C++ 语言支持指令以解决 C++ 语法错误。

如果你遇到与 C++ 语法相关的错误：

- 在模块映射中添加 `requires cplusplus`。
- 对于 C++11 或更高版本的特性，使用 `requires cplusplus11`。
- 验证你的头文件为 C/C++ 混合代码使用了恰当的 `#ifdef __cplusplus` 保护。

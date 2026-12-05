# 跟踪实现状态

比较嵌入式 Swift 与标准 Swift 在编译器和语言特性方面的支持情况。

## 嵌入式 Swift 语言特性

| **语言特性** | **嵌入式 Swift 目前是否支持** |
| --------------------------------------- | ------------------------------------------------------------ |
| *下面未列出的任何特性* | 是 |
| 库演进（弹性，resilience） | 否，长期有意不支持 |
| Objective-C 互操作 | 否，长期有意不支持 |
| 非 WMO 构建 | 否，长期有意不支持（应使用 WMO） |
| 存在类型（协议类型的值） | 是，但有一些限制。请参阅 <doc:Existentials> |
| Any | 是 |
| AnyObject | 是 |
| 元类型 | 是 |
| 无类型抛出（untyped throwing） | 是 |
| 弱引用、无主引用 | 否，尚不支持 |
| 非 final 的泛型类方法 | 否，长期有意不支持，请参阅 <doc:NonFinalGenericMethods> |
| 参数包（可变参数泛型） | 否，尚不支持 |

## 嵌入式标准库功能一览

下表说明了以下哪些标准库功能可以在嵌入式 Swift 中使用：

| **Swift 标准库功能** | **嵌入式 Swift 目前是否支持？** |
| ----------------------------------------------------- | ------------------------------------------------------------ |
| Array（动态堆分配容器） | 是 |
| 数组切片 | 是 |
| assert、precondition、fatalError | 部分支持，只能使用 StaticString 作为失败消息 |
| Bool、整数类型、浮点类型 | 是 |
| Codable、Encodable、Decodable | 否，长期有意不支持 |
| Collection 及相关协议 | 是 |
| 集合算法（sort、reverse） | 是 |
| CustomStringConvertible、CustomDebugStringConvertible | 是，但需要反射的除外（例如 Array 的 .description） |
| Dictionary（动态堆分配容器） | 是 |
| 浮点数转换为字符串 | 是 |
| 浮点数解析 | 是 |
| FixedWidthInteger 及相关协议 | 是 |
| Hashable、Equatable、Comparable 协议 | 是 |
| InputStream、OutputStream | 否 |
| 整数转换为字符串 | 是 |
| 整数解析 | 是 |
| KeyPath | 部分支持（仅支持指向存储属性的编译期常量键路径，且只能用于 MemoryLayout 和 UnsafePointer API） |
| 惰性集合 | 是 |
| ManagedBuffer | 是 |
| Mirror（运行时反射） | 否，长期有意不支持 |
| Objective-C 桥接 | 否，长期有意不支持 |
| Optional | 是 |
| print / debugPrint | 部分支持（仅支持 String、字符串插值、StaticString、整数、指针和布尔值，以及遵循 CustomStringConvertible 的自定义类型） |
| Range、ClosedRange、Stride | 是 |
| Result | 是 |
| Set（动态堆分配容器） | 是 |
| SIMD 类型 | 是 |
| StaticString | 是 |
| String（动态） | 是 |
| 字符串插值 | 部分支持（只有字符串、整数、布尔值以及遵循 CustomStringConvertible 的自定义类型可以被插值） |
| Unicode | 是 |
| Unsafe\[Mutable\]\[Raw\]\[Buffer\]Pointer | 是 |
| VarArgs | 是 |

## 非标准库特性

下表说明了以下哪些 Swift 特性可以在嵌入式 Swift 中使用：

| **Swift 特性** | **嵌入式 Swift 目前是否支持？** |
| ---------------------- | ------------------------------------------------------------ |
| Synchronization 模块 | 是 |
| Swift 并发 | 部分支持，实验性（actor 和任务的基本功能可在单线程并发模式下工作） |
| C 互操作 | 是 |
| C++ 互操作 | 部分支持，互操作库尚未构建 |
| ObjC 互操作 | 否，长期有意不支持 |
| 库演进 | 否，长期有意不支持 |

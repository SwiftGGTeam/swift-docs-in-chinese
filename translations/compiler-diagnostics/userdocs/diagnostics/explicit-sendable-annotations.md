# 公开类型声明上的显式 `Sendable` 标注（ExplicitSendable）

为所有没有 `Sendable` 标注的公开类型添加一条警告。

## 概述

启用后，如果某个公开类型不具备以下任何一项，编译器就会发出警告：
  - 对 `Sendable` 协议的遵循；
  - 对 `Sendable` 协议的不可用遵循；
  - 用于抑制推断的 `~Sendable` 遵循。

例如，对于这样一个简单的公开类型：
```
public struct S {
    let x: Int
}
```

由于它没有任何 `Sendable` 标注，这个诊断组会添加以下警告：
```
1 | public struct S {
  |               |- warning: public struct 'S' does not specify whether it is 'Sendable' or not [#ExplicitSendable]
  |               |- note: consider making struct 'S' conform to the 'Sendable' protocol
  |               `- note: make struct 'S' explicitly non-Sendable to suppress this warning
2 |     let x: Int
3 | }
```

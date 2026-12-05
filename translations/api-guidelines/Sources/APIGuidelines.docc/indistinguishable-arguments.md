# 无法区分的实参省略标签

当实参无法被有效区分时，省略所有标签。

## 概述

例如：`min(number1, number2)`、`zip(sequence1, sequence2)`。

实参标签出现在函数或方法的使用处：

```swift
func move(**from** start: Point, **to** end: Point)
x.move(**from:** x, **to:** y)
```

# 值保留的类型转换省略第一个标签

在执行值保留类型转换的构造器中，省略第一个实参标签。

## 概述

例如：`Int64(someUInt32)`。

第一个实参应该始终是转换的源。

```
extension String {
  // Convert `x` into its textual representation in the given radix
  init(**_** x: BigInt, radix: Int = 10)   // ← Note the initial underscore
}

text = "The value is: "
text += **String(veryLargeNumber)**
text += " and in hexadecimal, it's"
text += **String(veryLargeNumber, radix: 16)**
```

不过，在“缩窄”类型转换中，建议使用描述缩窄方式的标签。

```swift
extension UInt32 {
  /// Creates an instance having the specified `value`.
  init(**_** value: Int16)            // ← Widening, so no label
  /// Creates an instance having the lowest 32 bits of `source`.
  init(**truncating** source: UInt64)
  /// Creates an instance having the nearest representable
  /// approximation of `valueToApproximate`.
  init(**saturating** valueToApproximate: UInt64)
}
```

> 值保留的类型转换是一种[单态射](https://en.wikipedia.org/wiki/Monomorphism)，即源值的每一处不同都会导致结果值的不同。例如，从 `Int8` 到 `Int64` 的转换是值保留的，因为每个不同的 `Int8` 值都会被转换为不同的 `Int64` 值。然而，反方向的转换不可能是值保留的：`Int64` 可能的值比 `Int8` 所能表示的要多。
>
> 注意：能否取回原始值，与转换是否值保留无关。

# 属性包装器的实现要求（PropertyWrappers）

## 概述

如果一个类型标记了 `@propertyWrapper` 特性，它必须满足某些要求才能成为有效的属性包装器。

首先，所有属性包装器类型都必须有一个名为 `wrappedValue` 的属性。该属性不能是静态的，并且必须与属性包装器类型具有相同的访问级别。如果属性包装器提供了 `projectedValue` 属性，该属性也受相同要求的约束。

其次，属性包装器的构造器都不能是可失败的。此外，如果属性包装器的构造器有一个 `wrappedValue` 参数，该参数的类型必须与 `wrappedValue` 属性的类型相同，或者是该类型的 `@autoclosure`。

# 不必要的效果标记（UnnecessaryEffectMarker）

## 概述

当效果标记（`try`、`await` 或 `unsafe`）出现在一个不包含任何需要它的操作的表达式上时，就会发出这些警告。该标记可能是预先添加的，可能它原本所需要的操作已被移除，也可能解析后的表达式中并不包含预期会带有该效果的操作。

`UnnecessaryEffectMarker` 组涵盖：
- 在不调用任何抛出函数的表达式上使用 `try`
- 在不执行任何 `async` 操作的表达式上使用 `await`
- 在不包含任何不安全操作的表达式上使用 `unsafe`
- 在其 `Sequence` 具有安全遵循的 `for`-`in` 循环上使用 `unsafe`

## 示例

```swift
func greet(_ name: String) {
  print("Hello, \(name)")  // not throwing, not async, not unsafe
}

func caller() async throws {
  try greet("Ada")    // warning: no calls to throwing functions occur within 'try' expression
  await greet("Ada")  // warning: no 'async' operations occur within 'await' expression
  unsafe greet("Ada") // warning: no unsafe operations occur within 'unsafe' expression
}
```

## 如何修复

移除该标记：

```swift
func caller() async throws {
  greet("Ada")
}
```

## See Also

- <doc:unnecessary-unsafe>

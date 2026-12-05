# 变量从未被修改（VariableNeverMutated）

用于识别那些在初始化之后从未被修改、本可以改用 `let` 声明的局部 `var` 绑定的警告。

## 概述

当一个变量通过 `var` 引入，但从未被重新赋值或以其他方式修改时，可以改用 `let` 来声明它，从而明确表明该变量是常量。

## 示例

```swift
func swap(_ a: inout Int, _ b: inout Int) {
  var temp = a // warning: variable 'temp' was never mutated; consider changing to 'let' constant
  a = b
  b = temp
}
```

修复方法是将 `var` 改为 `let`：

```swift
func swap(_ a: inout Int, _ b: inout Int) {
  let temp = a
  a = b
  b = temp
}
```

## 子组

`VariableNeverMutated` 组包含以下子组，它也可以被单独启用或控制：

- <doc:weak-mutability>：当一个 `weak var` 绑定从未被修改、本可以改为 `weak let` 时发出警告。

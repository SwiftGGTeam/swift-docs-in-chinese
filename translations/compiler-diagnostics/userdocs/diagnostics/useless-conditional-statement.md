# 无用的条件语句（UselessConditionalStatement）

用于识别那些条件永远不可能为假的条件语句（`if`、`while` 和 `guard`）的警告。

## 概述

当 `if`、`while` 或 `guard` 语句的条件在静态上已知总是为真时，这个条件结构就是不必要的。对于 `if` 和 `while`，其主体总会执行（而一个没有 `break` 的 `while` 循环永远不会终止）；对于 `guard`，其 `else` 分支是不可达的。

## 示例

```
let x = 0
if case _ = x { // warning: 'if' condition is always true
  // ...
}

while case _ = x { // warning: 'while' condition is always true
  break
}

guard case _ = x else { // warning: 'guard' condition is always true, body is unreachable
  fatalError()
}
```

在上面的示例中，模式匹配条件（`case _ = ...`）永远不会失败。

## See Also

- [If 语句][if-statement]
- [Guard 语句][guard-statement]
- [While 语句][while-statement]

[if-statement]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/statements/#If-语句
[guard-statement]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/statements/#Guard-语句
[while-statement]: https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/statements/#While-语句

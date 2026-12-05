# 第一个实参构成语法短语时省略标签

否则，如果第一个实参构成语法短语的一部分，就省略它的标签，并将其前面的词附加到基本名称上。

## 概述

例如：`x.addSubview(y)`。

这条指南意味着，如果第一个实参*不*构成语法短语的一部分，它就应该有标签。

✅ 每个第一个实参都与基本名称一起读成语法短语的一部分，因此可以放心地省略其标签：

```swift
view.dismiss(**animated:** false)
let text = words.split(**maxSplits:** 12)
let studentsByName = students.sorted(**isOrderedBefore:** Student.namePrecedes)
```

⛔ 注意，短语传达正确的含义很重要。下面的写法虽然合乎语法，但表达了错误的意思。

```swift
view.dismiss(false)   // Don't dismiss? Dismiss a Bool?
words.split(12)       // Split the number 12?
```

还要注意，带有默认值的实参可以省略，在这种情况下它们不构成语法短语的一部分，所以它们应该始终带有标签。

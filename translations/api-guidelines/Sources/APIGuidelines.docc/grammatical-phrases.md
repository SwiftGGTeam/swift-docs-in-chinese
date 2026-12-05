# 优先使用合乎语法的英语短语

优先使用能让使用处构成合乎语法的英语短语的方法和函数名称。

## 概述

✅ 下面每一个在调用处都读作一个合乎语法的英语短语：

```swift
x.insert(y, at: z)          // "x, insert y at z"
x.subviews(havingColor: y)  // "x's subviews having color y"
x.capitalizingNouns()       // "x, capitalizing nouns"
```

⛔ 下面每一个都丢掉了使短语合乎语法的词，因此调用读起来不再像英语：

```swift
x.insert(y, position: z)
x.subviews(color: y)
x.nounCapitalize()
```

当第一个或前两个实参之后的实参对调用的含义并不重要时，流畅性降低是可以接受的：

```swift
AudioUnit.instantiate(
  with: description,
  **options: [.inProcess], completionHandler: stopProgressBar**)
```

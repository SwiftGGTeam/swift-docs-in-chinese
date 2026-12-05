# 为介词短语实参添加标签

当第一个实参构成介词短语的一部分时，为它添加实参标签。

## 概述

实参标签通常应该从介词开始。例如：`x.removeBoxes(havingLength: 12)`。

关于介词短语的更多信息，请参阅[介词短语](https://en.wikipedia.org/wiki/Adpositional_phrase#Prepositional_phrases)。关于介词的更多信息，请参阅[介词](https://en.wikipedia.org/wiki/Preposition)。

当前两个实参表示同一个抽象的各个部分时，会出现例外。

⛔ 把标签拆分到两个实参上，会把单一的抽象拆成两个互不相连的短语：

```swift
a.move(**toX:** b, **y:** c)
a.fade(**fromRed:** b, **green:** c, **blue:** d)
```

✅ 在这种情况下，让实参标签从介词*之后*开始，以保持抽象的清晰。

```swift
a.moveTo(**x:** b, **y:** c)
a.fadeFrom(**red:** b, **green:** c, **blue:** d)
```

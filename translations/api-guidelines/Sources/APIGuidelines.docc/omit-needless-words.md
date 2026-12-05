# 省略不必要的词

名称中的每个词都应该在使用处传达重要的信息。

## 概述

可能需要更多的词来澄清意图或消除歧义，但那些与读者已掌握的信息重复的词应该省略。特别是，应省略那些*仅仅重复*类型信息的词。

⛔ 在这个例子中，`Element` 这个词在调用处没有增加任何重要信息：

```swift
public mutating func removeElement(_ member: Element) -> Element?

allViews.removeElement(cancelButton)
```

✅ 这样的 API 会更好：

```swift
public mutating func remove(_ member: Element) -> Element?

allViews.remove(cancelButton) // clearer
```

有时为了避免歧义，重复类型信息是必要的，但一般来说，最好使用描述参数*角色*而不是其类型的词。详情请参阅 <doc:name-according-to-roles>。

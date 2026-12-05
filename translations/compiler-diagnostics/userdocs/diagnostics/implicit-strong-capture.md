# 弱捕获列表项的隐式强捕获（ImplicitStrongCapture）

## 概述

当你在闭包中使用了 `weak` 或 `unowned` 捕获列表项，但该对象却在外层的逃逸闭包中被隐式地以强引用捕获时，编译器会发出警告。这条警告会突出显示那些可能导致意外循环引用或意外延长对象生命周期的情况。

例如，考虑一个假想的 `DataService` 类，它使用基于回调的 API 从网络获取数据，将响应模型存入缓存，最后通知客户端有更新：

```swift
final class DataService: Sendable {
  func fetchData(using cache: Cache) {
    networkService.fetch { responseData in
      let result = DataModel(responseData)
      cache.store(result) { [weak self] in
        self?.notifyClients(with: result)
      }
    }
  }
}
```

在这里，`self` 看起来似乎在调用 `fetch` 期间被弱持有，因为它只在内层闭包中被弱捕获。然而，捕获列表项的存在会使外层闭包捕获一个对 `self` 的强引用。为了突出这一点，编译器会发出一条警告，指出所有权不匹配：

```
| final class DataService: Sendable {
|   func fetchData(using cache: Cache) {
|     networkService.fetch { responseData in
|                          |- note: 'self' implicitly strongly captured here
|                          `- note: add 'self' as a capture list item to silence
|       let result = DataModel(responseData)
|       cache.store(result) { [weak self] in
|                                   |- warning: 'weak' ownership of capture 'self' differs from implicitly-captured strong reference in outer scope
|                                   `- note: explicitly assign the capture list item to silence
|         self?.notifyClients(with: result)
|       }
```

要消除这条警告，请为外层闭包添加一个显式的捕获列表项，指定你想要的所有权。你也可以通过显式地为内层闭包的捕获列表项赋值（例如 `[weak x = x]`）来消除这条警告。

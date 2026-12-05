# 根据角色命名

根据变量、参数和关联类型的角色来命名，而不是根据它们的类型约束。

## 概述

⛔ 直接沿用类型名称无法让清晰性和表达力达到最佳：

```swift
var **string** = "Hello"
protocol ViewController {
  associatedtype **View**Type : View
}
class ProductionLine {
  func restock(from **widgetFactory**: WidgetFactory)
}
```

✅ 应该努力选择一个能表达实体*角色*的名称：

```swift
var **greeting** = "Hello"
protocol ViewController {
  associatedtype **ContentView** : View
}
class ProductionLine {
  func restock(from **supplier**: WidgetFactory)
}
```

如果一个关联类型与其协议约束绑定得非常紧密，以至于协议名称*就是*它的角色，可以在协议名称后附加 `Protocol` 来避免冲突：

```swift
protocol Sequence {
  associatedtype Iterator : Iterator**Protocol**
}
protocol Iterator**Protocol** { ... }
```

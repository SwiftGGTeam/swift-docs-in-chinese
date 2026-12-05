# 弥补弱类型信息

弥补弱类型信息，以明确参数的角色。

## 概述

尤其是当参数类型是 `NSObject`、`Any`、`AnyObject`，或者 `Int`、`String` 这样的基本类型时，使用处的类型信息和上下文可能无法完全传达意图。在这个例子中，声明可能是清晰的，但使用处却很含糊。

⛔ 两个参数名都没有弥补 `NSObject` 和 `String` 这种弱类型，因此调用处读起来很含糊：

```swift
func add(_ observer: NSObject, for keyPath: String)

grid.add(self, for: graphics) // vague
```

✅ 为了恢复清晰性，在每个弱类型参数前加上一个描述其角色的名词：

```swift
func add**Observer**(_ observer: NSObject, for**KeyPath** path: String)
grid.addObserver(self, forKeyPath: graphics) // clear
```

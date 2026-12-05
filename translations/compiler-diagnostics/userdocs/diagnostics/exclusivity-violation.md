# 访问重叠，但操作需要独占访问（ExclusivityViolation）

## 概述

Swift 要求在修改一个变量时对它拥有独占访问权。如果程序试图在某个变量正通过另一个名称被访问的过程中访问该变量，就会报错。通常可以在修改变量之前先创建它的一个局部副本来解决这些问题。

在下面的例子中，`count` 被作为 `inout` 实参传给 `modifyTwice`，从而被以修改为目的进行访问。这个对 `count` 的 `inout` 访问会持续整个 `modifyTwice` 函数调用期间。之所以发生独占性冲突，是因为在第一次访问仍在进行时，`modifier` 闭包又通过名称 `$0` 访问了 `count`。

```swift
func modifyTwice(_ value: inout Int, by modifier: (inout Int) -> ()) {
  modifier(&value)
  modifier(&value)
}

func testCount() {
  var count = 1
  modifyTwice(&count) { $0 += count } // error: overlapping accesses to 'count', but modification requires exclusive access; consider copying to a local variable
  print(count)
}
```

可以引入一个局部变量来记录 `modifier` 闭包应当加到其实参上的值，从而修复这个独占性冲突。

```swift
func modifyTwice(_ value: inout Int, by modifier: (inout Int) -> ()) {
  modifier(&value)
  modifier(&value)
}

func testCount() {
  var count = 1
  let incrementBy = count
  modifyTwice(&count) { $0 += incrementBy }
  print(count)
}
```

在这个更新后的程序中，`count` 和 `$0` 不再指向同一个变量，因此同时访问它们不会违反独占性。

另一个常见的独占性冲突来源是 `mutating` 方法修改 `self` 的情况：

```swift
extension Array {
    mutating func append(removingFrom other: inout Array<Element>) {
        while !other.isEmpty {
            self.append(other.removeLast())
        }
    }
}

var numbers = [1, 2, 3]
numbers.append(removingFrom: &numbers) // error: overlapping accesses to 'x', but modification requires exclusive access; consider copying to a local variable
```

`mutating` 方法在整个方法调用期间都会访问 `self`，因此在这个例子中，`numbers` 有两个相互冲突的长时访问：一个作为 `self`，另一个作为传给该方法的 `inout` 实参。同样，可以引入一个局部变量来消除冲突：

```swift
var numbers = [1, 2, 3]
var toAppend = numbers
numbers.append(removingFrom: &toAppend)
```

独占性检查在保障内存安全和实现编译器优化方面发挥着重要作用。要了解更多信息，请参阅 Swift.org 上的[博客文章][exclusivity-enforcement]。

## See Also

- [Swift 5 的独占性强制检查][exclusivity-enforcement]

[exclusivity-enforcement]: https://swift.swiftgg.team/blog/swift-5-exclusivity/

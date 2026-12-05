# 未使用的值（NoUsage）

## 概述

当某个值被计算或定义出来却从未被使用时，就会发出这些诊断。这通常意味着存在编程错误，比如漏掉了赋值，或者无意中丢弃了结果。

`NoUsage` 组涵盖了一系列值未被使用的情况，比如调用函数却忽略其返回值，或者声明了一个从未被读取的变量或常量。

## 示例

```swift
func sortedCopy(_ array: [Int]) -> [Int] {
    var copy = array
    copy.sort()   // ok: sort() mutates in place
    array.sorted() // warning: result of call to 'sorted()' is unused
    return copy
}
```

## 如何修复

- 使用这个结果，或者把它赋值给 `_` 以显式地丢弃它：

  ```swift
  _ = incrementGlobalCounter() // increment the counter without using the new value
  ```

- 如果忽略某个函数的返回值是有意为之，并且调用者经常这样做，那么就用 `@discardableResult` 标注这个函数：
  ```swift
  private var counter = 0
  
  @discardableResult // callers may not need to use the new value
  func incrementGlobalCounter() -> Int {
  	counter += 1
    return counter
  }
  ```
  
- 将未使用的绑定替换为 `_`：

  ```swift
  enum NetworkError: Error {
    case requestFailed(statusCode: Int, message: String)
    case timeout
  }
  
  func handle(_ error: NetworkError) {
    switch error {
    case .requestFailed(let statusCode, _):  // message not needed here
      print("Request failed with status \(statusCode)")
    case .timeout:
      print("Request timed out")
    }
  }
  ```

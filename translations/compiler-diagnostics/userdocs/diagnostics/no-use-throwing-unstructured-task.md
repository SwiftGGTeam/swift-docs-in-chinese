# 未使用的抛出型非结构化任务创建（NoUseUnstructuredThrowingTask）

## 概述

创建一个会抛出错误的非结构化 `Task`，却既不存储也不丢弃它的结果，意味着任务体抛出的任何错误都会被悄无声息地忽略。要消除这条警告，请显式地存储或丢弃这个任务引用。

例如：

```swift
func example() {
  Task { throw MyError() }
}
```

构建这段代码会产生一条关于未使用的非结构化任务的警告：

```
| func example() {
|   Task { throw MyError() }
|   `- warning: unstructured throwing task created by 'init(name:priority:operation:)' is not used, which may accidentally ignore errors thrown inside the task
|      note: to silence this warning, handle the error inside the task, or store/discard the task value explicitly
| }
```

通过存储任务引用并等待它，你就不会错过任务操作抛出的错误，因为等待 `task.value` 时会被强制使用 `try` 来处理抛出的错误：

```swift
let task = Task { throw MyError() }
try await task.value
```

或者，显式地忽略抛出的错误：

```swift
_ = Task { throw MyError() }
```

### 取消非结构化任务

保留非结构化任务引用的另一个原因是可以显式地取消它们：

```swift
let task = Task { try Task.sleep(for: .seconds(10)) }
task.cancel() // cancel and wake-up the sleeping task
try await task.value
```

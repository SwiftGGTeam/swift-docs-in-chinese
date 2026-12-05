# 调用 actor 隔离的 mutating 异步方法（ActorIsolatedMutatingAsync）

## 概述

在 actor 隔离的状态上调用 mutating 异步方法，会允许在修改期间对该状态进行并发访问，从而带来数据竞争的风险。要解决这个错误，请将状态复制到一个局部变量中，在副本上调用 mutating 异步方法，然后再将其写回。这样会覆盖掉并发发生的修改。

例如：

```swift
struct Backpack {
  var snacks = 5
  mutating func refill() async {
    snacks += await purchaseSnacks(current: snacks)
  }
}

@MainActor
class Hiker {
  var backpack = Backpack()

  func getReady() async {
    await backpack.refill()
  }

  func eatSnack() {
    backpack.snacks -= 1
  }
}
```

构建上面的代码会产生一个错误，指出在 actor 隔离的属性上调用了 mutating 异步函数：

```
|   func getReady() async {
|     await backpack.refill()
|           |        `- error: cannot call mutating async function 'refill()' on actor-isolated property 'backpack' [#ActorIsolatedMutatingAsync]
|           `- note: 'backpack' can be concurrently accessed during mutation, risking data races
|   }
```

`mutating async` 函数以 `inout` 的方式接收 `self`。这意味着 `backpack` 的值会被复制到 `refill` 中，然后在方法返回时再复制出来。`inout` 要求在整个调用期间拥有独占访问权。当 `refill` 被挂起时，主 actor 可以自由地去做其他工作。由于 `refill` 仍在修改 `backpack`，这就构成了数据竞争。如果 `eatSnack` 在 `refill` 完成之前运行，它会减少 `snacks`，但当 `refill` 写回过时的副本时，被吃掉的零食又会重新出现。

```swift
// Task 1: getReady()                  | // Task 2
await backpack.refill()
// copies backpack (snacks: 5)         |
// suspends...                         |
                                         eatSnack()
//                                     | // backpack.snacks is now 4
// resumes                             |
// purchaseSnacks returns 0            |
// writes back backpack (snacks: 5)    |
// backpack.snacks is 5                |
// eatSnack() was silently lost!       |
```

在可能的情况下，你可以通过将异步计算与修改分离来组织代码，从而避免使用 mutating 异步函数：

```swift
func getReady() async {
  // await the asynchronous computation
  let refill = await backpack.computeRefill()
  // apply the mutation synchronously
  backpack.apply(refill)
}
```

由于修改是同步进行的，在 `apply` 读取和写入 `backpack` 之间不会发生任何并发修改。如果在 `computeRefill` 挂起期间并发地调用了 `eatSnack`，`Hiker` 可能会买得太少，但吃掉零食导致的减少不会丢失。

如果不适合重新组织代码，可以将 `backpack` 复制到一个局部变量中，在调用处明确体现出可能发生的覆盖。这样，调用处就能表明 `backpack` 会在 `await` 之后被覆盖，而不是由于 `inout` 隐式地发生。由于 `copy` 是一个局部变量，它不会与其他任务共享，因此可以安全地修改。

```swift
func getReady() async {
  var copy = backpack
  await copy.refill()
  backpack = copy
}
```

## See also

- [输入输出参数](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/declarations/#In-Out-参数)
- [访问重叠，但操作需要独占访问（ExclusivityViolation）](exclusivity-violation.md)

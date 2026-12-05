# 运行时行为

了解 Swift 并发的运行时语义与你可能熟悉的其他运行时有何不同，并熟悉一些常见模式，以便在执行语义方面实现类似的最终效果。

Swift 的并发模型高度侧重于 async/await、actor 和任务，这意味着其他库或并发运行时中的一些模式无法直接套用到这个新模型中。在本节中，我们将探讨一些常见模式以及需要注意的运行时行为差异，并介绍在将代码迁移到 Swift 并发时如何处理它们。

## 使用任务组限制并发

有时你可能会遇到需要处理一大批工作的情况。

虽然可以像下面这样直接把“所有”工作项都加入任务组：

```swift
// Potentially wasteful -- perhaps this creates thousands of tasks concurrently (?!)

let lotsOfWork: [Work] = ...
await withTaskGroup(of: Something.self) { group in
  for work in lotsOfWork {
    // If this is thousands of items, we may end up creating a lot of tasks here.
    group.addTask {
      await work.work()
    }
  }

  for await result in group {
    process(result) // process the result somehow, depends on your needs
  }
}
```

如果你预计要处理成百上千个工作项，立即将它们全部加入队列可能效率不高。创建任务（在 `addTask` 中）时，会为该任务分配内存，以便挂起和执行它。虽然每个任务占用的内存并不多，但当创建数千个不会立即执行的任务时，内存占用就会变得相当可观。

遇到这种情况时，你可以像下面这样，手动限制任务组中并发添加的任务数量：

```swift
let lotsOfWork: [Work] = ... 
let maxConcurrentWorkTasks = min(lotsOfWork.count, 10)
assert(maxConcurrentWorkTasks > 0)

await withTaskGroup(of: Something.self) { group in
    var submittedWork = 0
    for _ in 0..<maxConcurrentWorkTasks {
        group.addTask { // or 'addTaskUnlessCancelled'
            await lotsOfWork[submittedWork].work() 
        }
        submittedWork += 1
    }
    
    for await result in group {
        process(result) // process the result somehow, depends on your needs
    
        // Every time we get a result back, check if there's more work we should submit and do so
        if submittedWork < lotsOfWork.count, 
           let remainingWorkItem = lotsOfWork[submittedWork] {
            group.addTask { // or 'addTaskUnlessCancelled'
                await remainingWorkItem.work() 
            }  
            submittedWork += 1
        }
    }
}
```

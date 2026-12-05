# 为具有不同语言表示的 API 编写文档

为可以从多种源语言调用的 API 编写文档。

## 概述

当一个符号在多种源语言中都有表示时，DocC 会在该符号的页面上添加一个源语言切换开关，让读者可以选择查看该符号在哪种语言中的表示。

你为该符号编写的文档——无论是写在源代码中声明旁边的，还是写在文档扩展文件中的——都会显示在该符号页面的所有语言版本中。

### 链接到具有不同语言表示的符号

在符号链接中引用某个符号时，你可以使用任意一种源语言中该符号路径的写法。例如，考虑一个带有 `@objc` 特性的 `Sloth` 类：

```swift
@objc(TLASloth) public class Sloth: NSObject {
    @objc public init(name: String, color: Color, power: Power) {
        self.name = name
        self.color = color
        self.power = power
    }
}
```

` ``Sloth/init(name:color:power:)`` ` 和 ` ``TLASloth/initWithName:color:power:`` ` 引用的都是同一个 Sloth 构造器。

无论你在符号链接中使用哪种源语言的写法，DocC 都会让页面上的链接文本与读者所选源语言版本页面中的符号名称保持一致。如果该符号在读者所选的源语言中没有表示，链接文本将使用声明该符号的语言中的符号名称。

有关链接到符号的更多信息，请参阅 <doc:linking-to-symbols-and-other-content>。

### 为特定语言的参数和返回值编写文档

当一个符号在不同源语言的表示中具有不同的参数或返回值时，DocC 会隐藏那些不适用于读者所选源语言版本页面的参数或返回值文档。例如，考虑一个带有 `error` 参数和 `BOOL` 返回值的 Objective-C 方法，它在 Swift 中对应一个没有返回值的抛出函数：

**Objective-C 定义**

```objc
/// - Parameters:
///   - someValue: Some description of this parameter.
///   - error: On output, a pointer to an error object that describes why "doing something" failed, or `nil` if no error occurred.
/// - Returns: `YES` if "doing something" was successful, `NO` if an error occurred.
- (BOOL)doSomethingWith:(NSInteger)someValue
                  error:(NSError **)error;
```

**生成的 Swift 接口**

```swift
func doSomething(with someValue: Int) throws
```

由于该方法的 Swift 表示只有“someValue”参数，并且没有返回值，DocC 会在该符号页面的 Swift 版本中隐藏“error”参数的文档和返回值的文档。

@Row {
  @Column {
    ![](params-1-swift)    
  }
  @Column {
    ![](params-1-objc)
  }    
}

对于在 Swift 中对应抛出函数的方法，你不需要为 Objective-C 表示中的“error”参数或 Objective-C 特有的返回值编写文档。DocC 会自动在该符号页面的 Objective-C 版本中为“error”参数添加一段通用描述。如果你想自定义这段文档，可以手动为“error”参数编写文档。这样做不会改变该符号页面的 Swift 版本。

当 Swift 表示返回 `Void` 时——这对应 Objective-C 中的 `BOOL` 返回值（就像上面的示例一样）——DocC 会在该符号页面的 Objective-C 版本中添加一段关于 `BOOL` 返回值的通用描述。

@Row {
  @Column {
    ![](params-2-swift)    
  }
  @Column {
    ![](params-2-objc)
  }    
}

当 Swift 表示返回一个值时——这对应 Objective-C 中的 `nullable` 返回值——DocC 会在该符号页面的 Objective-C 版本中扩展你的返回值文档，说明该方法在发生错误时返回 `nil`，除非你的文档已经涵盖了这一行为。例如，考虑下面这个 Swift 抛出函数及其对应的 Objective-C 接口：

**Swift 定义**

```swift
/// - Parameters:
///   - someValue: Some description of this parameter.
/// - Returns: Some general description of this return value.
@objc func doSomething(with someValue: Int) throws -> String
```

**生成的 Objective-C 接口**

```objc
- (nullable NSString *)doSomethingWith:(NSInteger)someValue
                                 error:(NSError **)error;
```

对于具有一个参数和非可选返回值的 Swift 表示，DocC 会原样显示“someValue”参数的文档和返回值的文档。对于具有两个参数和可为空返回值的 Objective-C 表示，DocC 会显示“someValue”参数的文档和通用的“error”参数文档，并在返回值文档中追加一段通用描述，说明该方法遇到错误时会返回 Objective-C 特有的 `nil` 返回值。

@Row {
  @Column {
    ![](params-3-swift)    
  }
  @Column {
    ![](params-3-objc)
  }    
}

> Tip: 如果你为一个在 Swift 中对应抛出函数的方法编写了 Objective-C 特有的 `nil` 返回值文档，但提供给读者的信息并不比“On failure, this method returns `nil`”更多，可以考虑删除这段手写的文档，让 DocC 只在该符号页面的 Objective-C 版本中显示它关于 Objective-C 特有 `nil` 返回值的通用描述。

你编写的返回值文档会同时显示在该符号页面的 Swift 版本和 Objective-C 版本中。如果你的返回值文档已经说明了该方法在失败或遇到错误时返回 `nil`，DocC 就不会在 Objective-C 页面中添加它的通用 `nil` 返回值描述，但你编写的这段 Objective-C 特有的文档会显示在该页面的 Swift 版本中，而在 Swift 版本中该符号的返回类型是非可选的。

<!-- Copyright (c) 2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->

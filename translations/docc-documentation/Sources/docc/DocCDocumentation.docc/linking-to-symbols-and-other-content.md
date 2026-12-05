# 链接到符号和其他内容

使用链接在页面之间进行导航。

## 概述

DocC 支持以下几种链接类型，用于在页面之间导航：

| 类型 | 用途 
| -------- | ----- 
| 符号 | 链接到文档中某个符号的参考页面。
| 文章 | 链接到文档目录中的某篇文章或 API 集合。
| 教程 | 链接到文档目录中的某个教程。
| 网页 | 链接到外部 URL。

当你在文章内容中链接到某个符号时，DocC 会自动在被提及符号的页面上创建一个指向提及该符号的文章的“提及于”（mentioned in）链接。这些“提及于”链接可以帮助读者找到那些将特定符号放在具体情境中加以说明、或者描述如何使用该符号完成某项任务的概念性内容。

只有当*文章*链接到某个符号，并且该链接出现在文章的*内容*中时，DocC 才会创建“提及于”链接。主题组（用于将文档组织成由主题和子主题构成的层级结构）中的链接不会产生“提及于”链接。关于主题组的更多信息，请参阅 <doc:adding-structure-to-your-documentation-pages>。

> Earlier Versions:
> 在 Swift-DocC 6.2 之前，自动生成“提及于”链接需要你向 `docc` 传入 `--enable-experimental-mentioned-in` 命令行标志。这个标志从 Swift-DocC 6.0 起可用。

### 导航到符号

要添加指向模块中某个符号的链接，请用一对双反引号（\`\`）把符号名称括起来：

```markdown
``Sloth``
```

对于指向成员符号或嵌套类型的链接，请在链接中包含该符号的路径：

```markdown
``Sloth/eat(_:quantity:)``
``Sloth/Food``
```

DocC 会相对于链接所在的上下文来解析符号链接。这使得类型的文档注释中的链接在引用该类型的成员时，可以在符号路径中省略类型名称。例如，在下面的 `Sloth` 结构体中，符号链接 `init(name:color:power:)` 省略了符号路径中的 `Sloth/` 部分：

```swift
/// ...
/// You can create a sloth using ``init(name:color:power:)``.
public struct Sloth { //           ╰──────────┬──────────╯
    /// ...           //                      ╰─────refers-to────╮
    public init(name: String, color: Color, power: Power) { // ◁─╯ 
        /* ... */ 
    }         
}
```

如果 DocC 无法在当前上下文中解析某个链接，它会逐步将搜索范围扩大到外层作用域。这使得从同一类型的一个成员指向另一个成员的链接，可以在符号路径中省略外层类型的名称。例如，在下面的 `Sloth` 结构体中，`energyLevel` 属性的文档注释中的符号链接 `eat(_:quantity:)` 省略了符号路径中的 `Sloth/` 部分：

```swift
/// ...
public struct Sloth {
    /// ... 
    /// Restore the sloth's energy using ``eat(_:quantity:)``.
    public var energyLevel = 10 //         ╰───────┬──────╯       
                                //                 │ 
    /// ...                     //                 ╰──────refers-to─────╮
    public mutating func eat(_ food: Food, quantity: Int) -> Int { // ◁─╯ 
        /* ... */
    }
}
```

> Note:
如果你更喜欢绝对符号链接，可以在符号路径前加上一个前导斜杠，后面跟着该符号所属模块的名称：
>
> ```markdown
> ``/SlothCreator/Sloth``
> ``/SlothCreator/Sloth/eat(_:quantity:)``
> ``/SlothCreator/Sloth/Food``
> ```
>
> DocC 会从模块的作用域而不是链接所在的上下文来解析绝对符号链接。

符号路径是区分大小写的，这意味着名称相同但大小写不同的符号不会产生歧义。例如，考虑一个同时具有 `color` 属性和 `Color` 枚举类型的 `Sloth` 结构体：

```swift
public struct Sloth {
    public var color: Color 

    public enum Color {
        /* ... */
    }
}
```

符号链接 ` ``Sloth/color`` ` 明确地指向 `color` 属性，而符号链接 ` ``Sloth/Color`` ` 明确地指向内部的 `Color` 类型。

#### 具有多种语言表示形式的符号

对于在多种编程语言中都有表示形式的符号，指向它们的符号链接可以使用任意一种源语言的符号路径。例如，考虑一个带有 `@objc` 特性的 `Sloth` 类：

```swift
@objc(TLASloth) public class Sloth: NSObject {
    @objc public init(name: String, color: Color, power: Power) {
        self.name = name
        self.color = color
        self.power = power
    }
}
```

你可以使用任意一种源语言的符号路径，编写指向 Sloth 构造器的符号链接：

**Swift 名称**

```markdown
``Sloth/init(name:color:power:)``
```

**Objective-C 名称**

```markdown
``TLASloth/initWithName:color:power:``
```

#### 有歧义的符号链接

在某些情况下，符号的路径并不唯一。这会导致某个符号链接具体指向哪个符号变得有歧义。例如，考虑一个 `Color` 结构体，它具有表示颜色分量的 `red`、`green` 和 `blue` 属性，以及表示若干预定义颜色值的静态属性：

```swift
public struct Color {
    public var red, green, blue: Double
}

extension Color {
    public static let red    = Color(red: 1.0, green: 0.0, blue: 0.0)
    public static let purple = Color(red: 0.5, green: 0.0, blue: 0.5)
    public static let blue   = Color(red: 0.0, green: 0.0, blue: 1.0)
}
```

`red` 属性和 `red` 静态属性的符号路径都是 `Color/red`。由于它们是不同类型的符号，你可以通过添加一个表示符号类型的后缀来消除 ` ``Color/red`` ` 的歧义。

下面的例子展示了一个指向 `red` 属性的符号链接：

```markdown
``Color/red-property``
```

下面的例子展示了一个指向 `red` 静态属性的符号链接：

```markdown
``Color/red-type.property``
```

DocC 支持在符号链接中使用以下符号类型来消除歧义：

| 符号类型 | 后缀 |
|-------------------|-------------------|
| 枚举 | `-enum`           |
| 枚举成员 | `-enum.case`      |
| 协议 | `-protocol`       |
| 类型别名 | `-typealias`      |
| 关联类型 | `-associatedtype` |
| 结构体 | `-struct`         |
| 类 | `-class`          |
| 函数 | `-func`           |
| 运算符 | `-func.op`        |
| 属性 | `-property`       |
| 类型属性 | `-type.property`  |
| 方法 | `-method`         |
| 类型方法 | `-type.method`    |
| 下标 | `-subscript`      |
| 类型下标 | `-type.subscript` |
| 构造器 | `-init`           |
| 析构器 | `-deinit`         |
| 全局变量 | `-var`            |
| 实例变量 | `-ivar`           |
| 宏 | `-macro`          |
| 模块 | `-module`         |
| 命名空间 | `-namespace`      |
| HTTP 请求 | `-httpRequest`    |
| HTTP 参数 | `-httpParameter`  |
| HTTP 响应 | `-httpResponse`   |
| HTTP 正文 | `-httpBody`       |
| 字典 | `-dictionary`     |
| 字典键 | `-dictionaryKey`  |

你可以从 DocC 关于有歧义符号链接的警告中找到这些符号类型后缀。对于与有歧义的符号路径相匹配的每个符号，DocC 都会建议一种消除歧义的方式。

符号类型后缀可以包含一个源语言标识符前缀，例如用 `-swift.enum` 代替 `-enum`。不过，语言标识符并不能消除链接的歧义。


在上面的例子中，与有歧义的符号路径相匹配的两个符号属于不同的符号类型。如果与有歧义的符号路径相匹配的符号属于相同的符号类型，例如 Swift 中的重载方法，那么符号类型后缀就无法消除链接的歧义。在这种情况下，DocC 会使用符号类型签名中的信息来消除歧义。例如，考虑 SlothCreator 示例中的 `Sloth` 结构体，它有两个不同的 `update(_:)` 方法：

```swift
/// Updates the sloth's power.
///
/// - Parameter power: The sloth's new power.
mutating public func update(_ power: Power) {
    self.power = power
}

/// Updates the sloth's energy level.
///
/// - Parameter energyLevel: The sloth's new energy level.
mutating public func update(_ energyLevel: Int) {
    self.energyLevel = energyLevel
}
```

这两个方法的符号路径都是 `SlothCreator/Sloth/update(_:)`。在这个例子中，两者都只有一个参数，第一个重载的参数类型是 `Power`，第二个重载的参数类型是 `Int`。DocC 会利用这一参数类型信息，建议分别添加 `(Power)` 和 `(Int)` 来消除各个重载的歧义。

下面的例子展示了一个主题组，其中包含指向这两个 `Sloth/update(_:)` 方法的、已消除歧义的符号链接：

```markdown
### Updating Sloths

- ``Sloth/update(_:)-(Power)``
- ``Sloth/update(_:)-(Int)``
```

如果有更多的重载，并且带有更多的参数和返回值，DocC 可能会建议组合使用参数类型和返回值类型，以唯一地消除每个重载的歧义。例如，考虑一个假想的天气服务，它的 `forecast(for:at:)` 方法有以下三个重载，这些重载具有不同的参数类型和不同的返回类型：

```swift
public func forecast(for days: DateInterval, at location: Location) -> HourByHourForecast     { /* ... */ }
public func forecast(for day:  Date,         at location: Location) -> MinuteByMinuteForecast { /* ... */ }
public func forecast(for day:  Date,         at location: Location) -> HourByHourForecast     { /* ... */ }
```

第一个重载是唯一一个第一个参数类型为 `DateInterval` 的重载。第二个参数的类型对于消除这个重载的歧义并非必要，而且在三个重载中都相同，因此 DocC 建议添加 `(DateInterval,_)` 来消除第一个重载的歧义。

第二个重载是唯一一个返回值类型为 `MinuteByMinuteForecast` 的重载，因此 DocC 建议添加 `‑>MinuteByMinuteForecast` 来消除第二个重载的歧义。

第三个重载的参数类型与第二个重载相同，返回值与第一个重载相同，因此单靠参数类型或返回类型都无法唯一地消除这个重载的歧义。在这种情况下，DocC 会考虑组合使用参数类型和返回类型来消除这个重载的歧义。它的第一个参数类型与第一个重载不同，返回类型与第二个重载不同。这些信息结合在一起，就能唯一地消除第三个重载的歧义，因此 DocC 建议添加 `(Date,_)‑>HourByHourForecast` 来消除第三个重载的歧义。

你可以从 DocC 关于有歧义符号链接的警告中，找到每个重载所需的参数类型和返回类型的最小组合。

下面的例子展示了一个主题组，其中包含指向前面三个 `forecast(for:at:)` 方法的、已消除歧义的符号链接：

```markdown
### Requesting weather forecasts

- ``forecast(for:at:)-(DateInterval,_)``
- ``forecast(for:at:)->MinuteByMinuteForecast``
- ``forecast(for:at:)->(Date,_)->HourByHourForecast``
```

> Earlier Versions:
> 在 Swift-DocC 6.1 之前，不支持使用参数类型或返回类型来消除歧义。

如果 DocC 既无法使用符号类型后缀，也无法使用参数类型名称和返回类型名称的组合来消除符号链接的歧义，它就会退而使用每个符号唯一标识符的简短哈希值来消除符号链接的歧义。你可以从 DocC 关于有歧义符号链接的警告中找到这些哈希值。下面的例子展示了与前面相同的主题组，其中包含指向那三个 `forecast(for:at:)` 方法的符号链接，但使用每个符号唯一标识符的哈希值来消除歧义：

```markdown
### Requesting weather forecasts

- ``forecast(for:at:)-3brnk``
- ``forecast(for:at:)-4gcpg``
- ``forecast(for:at:)-7f3u``
```

下表展示了 DocC 所支持的几种链接消歧后缀的示例：

| 消歧类型 | 示例 | 含义
| ------------------------------- | --------------- | ------------
| 符号类型 | `-enum`         | 该符号是一个枚举。
| 参数类型名称 | `-(Int,_,_)`    | 该符号有三个参数，且第一个参数是 `Int` 值。
| ^                               | `-()`           | 该符号没有参数。
| 返回类型名称 | `->String`      | 该符号返回一个 `String` 值。
| ^                               | `->(_,_)`       | 该符号返回一个包含两个元素的元组。
| 参数和返回类型名称 | `-(Bool)->()`   | 该符号有一个 `Bool` 参数，并且没有返回值。
| 符号标识符哈希值 | `-4gcpg`        | 该符号唯一标识符的哈希值是“`4gcpg`”。

### 导航到文章

要添加指向某篇文章的链接，请依次使用小于号（`<`）、`doc` 关键字、冒号（`:`）、不带文件扩展名的文章文件名，以及大于号（`>`）。

```markdown
<doc:GettingStarted>
```

如果文章的文件名中包含空白字符，请将每一段连续的空白字符替换为一个短横线。例如，指向文件名为“Getting Started.md”的文章的链接是

```markdown
<doc:Getting-Started>
```

DocC 解析该链接时，会使用文章的页面标题作为链接的文本。指向教程的链接也遵循同样的格式。

```markdown
<doc:SlothCreator>
```

如果你有一个文章文件和一个教程文件的基本名称相同，DocC 会将 `<doc:BaseName>` 链接解析到文章。如果要改为引用教程，你可以在路径前加上一个 `tutorials` 组成部分，前面带不带斜杠都可以：

```markdown
<doc:tutorials/BaseName>
<doc:/tutorials/BaseName>
```

> Tip: 你也可以使用 `<doc:>` 语法链接到符号。只需将符号的路径插入冒号（`:`）和结尾的大于号（`>`）之间即可。
`<doc:Sloth/init(name:color:power:)>`

### 导航到标题或任务组

要添加指向其他页面上的某个标题或任务组的链接，请使用一个指向该页面的 `<doc:>` 链接，并在链接末尾加上一个井号（`#`），后面跟着标题的名称。如果标题文本中包含空白字符或标点字符，请将每一段连续的空白字符替换为一个短横线，并且可以选择移除标点字符。

例如，考虑下面这个包含若干标点字符的三级标题：

```markdown
### (1) "Example": Sloth's diet.
```

指向这个标题的链接既可以包含标题文本中的所有标点字符，也可以移除部分或全部标点字符。

```markdown
<doc:OtherPage#(1)-"Example":-Sloth's-diet.>
<doc:OtherPage#1-Example-Sloths-diet>
```

> Note:
> 指向符号页面上的标题或任务组的链接使用 `<doc:>` 语法。

要添加指向当前页面上的某个标题或任务组的链接，请使用一个以标题名称开头的 `<doc:>` 链接。如果你愿意，也可以在标题名称前加上井号（`#`）前缀。例如，下面这两个链接都会解析到当前页面上名为“Some heading title”的标题：

```markdown
<doc:#Some-heading-title>
<doc:Some-heading-title>
```

如果某个任务组为空，或者其中没有任何链接能够成功解析，就无法链接到该任务组，因为它会在渲染后的页面中被省略。不支持链接到自动生成的按符号种类划分的任务组。

> Earlier Versions:
> 在 Swift-DocC 6.0 之前，不支持链接到任务组。上面的语法只适用于指向普通标题的链接。
>
> 在 Swift-DocC 5.9 之前，指向同一页面上标题的链接不支持前导井号（`#`）字符。

### 包含网页链接

要包含一个普通的网页链接，请添加一对方括号（`[]`）和一对圆括号（`()`）。然后在方括号中添加链接的文本，并在圆括号中添加链接的 URL。

```markdown
[Apple](https://www.apple.com)
```

<!-- Copyright (c) 2023-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->

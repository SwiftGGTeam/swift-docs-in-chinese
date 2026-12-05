# 在源文件中编写符号文档

为你的符号添加参考文档，说明如何使用它们。

## 概述

精心设计的 API 有一个共同的特点：易于阅读，几乎可以自我说明。然而，单凭 API 本身无法像清晰的文档那样传达重要的信息，例如：

* 框架或包的整体架构
* API 中各组件之间的关系和依赖
* 使用 API 时出现的边界条件、副作用和错误

例如，DocC 会在文档中为下面的方法生成一个条目，但这个条目并没有传达任何细节，既没有说明调用该方法时会发生什么，也没有说明传给它的值是否有任何限制：

```swift
// Eat the provided specialty sloth food.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
    ...
}
``` 

为了帮助使用你的 API 的人更好地理解它，请按照下面各节中的步骤，为项目中的公开符号添加文档注释。DocC 会编译这些注释，并生成格式化的文档，供你分享给用户。

### 为每个符号添加基本描述

编写优秀文档的第一步，是为框架中的每个公开符号添加一句话的摘要或概要，并在必要时添加*讨论*（Discussion）部分，即关于该符号及其用法的更多细节。讨论部分是文档中提供关于符号及其用法的更多细节的区域。

摘要用于描述一个符号，并在其名称的基础上补充更多细节。尽量让摘要简短而精确；使用一个句子或句子片段，最好不超过 150 个字符。使用纯文本，避免包含链接、技术术语或其他符号名称。摘要会出现在 DocC 生成的文档页面中。

如果某个符号已经有一条以两个正斜杠（`//`）开头的源代码注释，请再插入一个正斜杠（`/`），将其转换为文档注释。DocC 会将文档注释的第一行用作摘要。

```swift
/// Eat the provided specialty sloth food.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
```

> Tip: DocC 也支持多行文档注释。以一个正斜杠和两个星号（`/**`）开始注释，并以一个星号和一个正斜杠（`*/`）结束注释。你在两者之间添加的内容就会成为文档。

当你需要为某个符号提供更多内容时，可以在符号的摘要下方直接添加一个或多个段落，以创建讨论部分。你要包含的内容取决于你正在编写文档的符号类型：

* 对于属性，说明它如何影响其所属对象的行为。描述典型的用法以及任何允许的值或默认值。
* 对于方法，描述它的使用模式以及任何副作用或额外的行为。着重说明该方法是否异步执行，或者是否会执行任何开销较大的操作。
* 对于枚举成员或常量，简明地描述它所代表的含义。

插入空行可以将文本分成不同的段落。

```swift
/// Eat the provided specialty sloth food.
///
/// Sloths love to eat while they move very slowly through their rainforest 
/// habitats. They are especially happy to consume leaves and twigs, which they 
/// digest over long periods of time, mostly while they sleep.
/// 
/// When they eat food, a sloth's `energyLevel` increases by the food's `energy`.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
``` 

你添加的所有段落都会出现在 DocC 生成的符号参考页面中的 Discussion 标题下方。

为讨论部分编写内容时，请使用文档标记。更多信息，请参阅 <doc:formatting-your-documentation-content>。

### 描述方法的参数

对于接受参数的方法，请在摘要下方直接记录这些参数；如果你愿意，也可以在讨论部分下方记录。单独描述每个参数。讨论它的用途，并在必要时说明可接受的取值范围。

DocC 支持两种记录方法参数的方式。你可以使用一个参数“部分”（section），也可以使用一个或多个参数“字段”（field）。两者都使用 Markdown 的列表语法。

参数“部分”使用单个顶层无序列表项：以连字符（`-`）、星号（`*`）或加号（`+`）开头，后面跟一个空格、复数形式的 `Parameters` 关键字（不区分大小写）和一个冒号（`:`）。各个参数使用*嵌套的*列表项：以两个空格的缩进开头，接着是连字符（`-`）、星号（`*`）或加号（`+`）、一个空格、参数名、一个冒号，以及该参数的格式化文档。

```swift
/// - Parameters:
///   - food: The food for the sloth to eat.
///   - quantity: The quantity of the food for the sloth to eat.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
```

参数“字段”为每个参数分别使用一个顶层无序列表项：以连字符（`-`）、星号（`*`）或加号（`+`）开头，后面跟一个空格、单数形式的 `Parameter` 关键字（不区分大小写）、一个空格、参数名、一个冒号，以及该参数的格式化文档。

```swift
/// - Parameter food: The food for the sloth to eat.
/// - Parameter quantity: The quantity of the food for the sloth to eat.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
```

> Note: 参数*部分*使用复数形式的“parameter**s**”关键字，而参数*字段*使用单数形式的“parameter”关键字。

为方法的参数添加文档之后，在网页浏览器中预览它，查看渲染后的内容。

![一张截图，展示了 eat(_:quantity:) 方法渲染后的文档。](3_eat)

在像 Swift 这样参数可以同时拥有外部名称（也称为“实参标签”）和内部名称的语言中，请使用内部名称来记录该参数。在 Swift——或其他 API 设计规范与 [Swift 的规范][api-design]类似的语言——中，外部参数名称有时会使用“of”、“in”、“with”、“at”、“to”或“by”之类的词，让调用处构成合乎语法的英语短语。例如：
- `firstIndex(`**`of`**` element: ...)`
- `isValidDate(`**`in`**` calendar: ...)`
- `starts(`**`with`**` possiblePrefix: ...)`
- `remove(`**`at`**` position: ...)`
- `distance(`**`to`**` other: ...)`
- `sort(`**`by`**` areInIncreasingOrder: ...)`

[api-design]: https://swift.swiftgg.team/documentation/api-design-guidelines/#parameter-names

如果脱离了调用处的实参及其变量名这些上下文，就很难理解这些外部名称指的是什么。


#### 更详细地描述参数

有些参数需要不止一个段落的文档才能说清楚。例如：
- 对于布尔参数，如果参数名不足以说明问题，额外的文档可以描述传入 `true` 或 `false` 值各自的效果。
- 对于枚举参数，如果参数名与成员名的组合不足以说明问题，额外的文档可以描述传入每个成员的效果。
- 对于闭包参数，如果参数名不足以说明问题，额外的文档可以描述该闭包的输入。

如果参数描述跨越不止一个段落，你需要将第二个段落缩进到所在列表项的起始位置。在参数*部分*中，你需要将第二个段落缩进四个空格，使段落的第一个字符与参数名的第一个字母对齐。在参数*字段*中，你需要将第二个段落缩进两个空格，使段落的第一个字符与 `Parameter` 关键字中的 `P` 对齐。

与其他包含多个段落的列表项一样，当第一个段落也另起一行（并缩进）时，这种缩进有时会更加清晰：

@TabNavigator {
    @Tab("First paragraph on the same line as the tag") {
        ```
        /// - Parameters:
        ///   - someParameterName: This is first paragraph of the the parameter descriptions.
        ///     
        ///     This is a another paragraph of the parameter's description.
        ```
    }
    @Tab("First paragraph on a new line") {
        ```
        /// - Parameters:
        ///   - someParameterName: 
        ///     This is first paragraph of the the parameter descriptions.
        ///     
        ///     This is a another paragraph of the parameter's description.
        ```
    }
}

### 描述方法的返回值

对于返回值的方法，请在文档注释中包含一个 Returns 部分，用于描述返回的值。如果返回值是可选类型，请说明该方法在什么情况下返回 `nil`。

除了必须位于摘要之后，Returns 部分在文档注释中的位置没有任何限制。

Returns 部分包含单个顶层无序列表项：以连字符（`-`）、星号（`*`）或加号（`+`）开头，后面跟一个空格、`Returns` 关键字（不区分大小写）、一个冒号，以及描述返回值的格式化文档。

```swift
/// - Returns: The sloth's energy level after eating.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
```

如果返回值描述跨越不止一个段落，你需要将第二个段落缩进两个空格，使段落的第一个字符与 `Returns` 关键字中的 `R` 对齐。与包含多个段落的参数列表项一样，当第一个段落也另起一行（并缩进）时，这种缩进有时会更加清晰：

@TabNavigator {
    @Tab("First paragraph on the same line as the tag") {
        ```
        /// - Returns: This is the first paragraph of the return value description.
        ///   
        ///   This is a another paragraph of the return value description.
        ```
    }
    @Tab("First paragraph on a new line") {
        ```
        /// - Returns: 
        ///   This is the first paragraph of the return value description.
        ///   
        ///   This is a another paragraph of the return value description.
        ```
    }
}

> Note: DocC 只支持一个 Returns 部分。包含多个该部分会导致未定义的行为。

### 描述方法抛出的错误

如果方法可能抛出错误，请在文档注释中添加一个 Throws 部分。说明导致该方法抛出错误的情况，并列出可能出现的错误类型。

与 Returns 部分类似，除了必须位于摘要之后，Throws 部分的位置没有任何限制。

Throws 部分包含单个列表项，其中包含 `Throws` 关键字。在冒号（:）之后添加描述错误的内容。

如果错误描述跨越不止一个段落，你需要将第二个段落缩进两个空格，使段落的第一个字符与 `Throws` 关键字中的 `T` 对齐。

```swift
/// - Throws: `SlothError.tooMuchFood` if the quantity is more than 100.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
```

> Note: DocC 只支持一个 Throws 部分。包含多个该部分会导致未定义的行为。

### 为符号文档打造更丰富的体验

如下面的例子所示，包含前面提到的各个部分的文档注释，能够为开发者提供比单行源代码注释多得多的信息：

```swift
/// Eat the provided specialty sloth food.
///
/// Sloths love to eat while they move very slowly through their rainforest 
/// habitats. They're especially happy to consume leaves and twigs, which they 
/// digest over long periods of time, mostly while they sleep.
///
/// When they eat food, a sloth's `energyLevel` increases by the food's `energy`.
///
/// - Parameters:
///   - food: The food for the sloth to eat.
///   - quantity: The quantity of the food for the sloth to eat.
///
/// - Returns: The sloth's energy level after eating.
///
/// - Throws: `SlothError.tooMuchFood` if the quantity is more than 100.
mutating public func eat(_ food: Food, quantity: Int) throws -> Int {
 ```

此外，DocC 还提供了一些功能，让你可以为符号创建更加丰富的文档：

* 在引用项目中的其他符号时，使用符号链接而不是代码字体。在浏览器中查看时，符号链接可以让你在项目的文档中快速导航。更多信息，请参阅 <doc:formatting-your-documentation-content>。
* 使用扩展文件为符号提供额外的内容，例如代码示例和图片，并帮助将源代码内注释的篇幅控制在可管理的范围内。更多信息，请参阅 <doc:adding-supplemental-content-to-a-documentation-catalog>。

<!-- Copyright (c) 2021-2026 Apple Inc and the Swift Project authors. All Rights Reserved. -->

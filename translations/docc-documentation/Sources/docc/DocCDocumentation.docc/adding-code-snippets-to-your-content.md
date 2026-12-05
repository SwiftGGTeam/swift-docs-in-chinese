# 在内容中添加代码片段

@Metadata {
    @Available("Swift", introduced: "5.7")
    @TitleHeading("Article")
 }

创建并引入代码片段，用来演示你的 API 并提供其用法示例。

## 概述


DocC 支持在代码中使用代码清单，详见 <doc:formatting-your-documentation-content>。除了直接写在标记中的代码清单之外，Swift 包管理器和 DocC 还支持经过编译器验证的代码示例，称为“代码片段”（snippet）。

Swift 包管理器会查找并构建包中 `Snippets` 目录下的所有代码。DocC 支持引用这些文件的全部或部分内容，将其作为代码清单展示。除了用代码片段展示代码示例之外，你还可以直接在命令行中运行代码片段。这样，你就可以在开发 App 或库的过程中，验证文档中引用的代码示例能否持续通过编译。

### 添加 Swift DocC 插件

要生成或预览包含代码片段的文档，请将 [swift-docc-plugin](https://github.com/apple/swift-docc-plugin) 作为依赖添加到你的包中。

例如，使用以下命令：

```bash
swift package add-dependency https://github.com/apple/swift-docc-plugin --from 1.1.0
```

或者编辑 `Package.swift` 来添加依赖：

```
let package = Package(
    // name, platforms, products, etc.
    dependencies: [
        // other dependencies
        .package(url: "https://github.com/swiftlang/swift-docc-plugin", from: "1.1.0"),
    ],
    targets: [
        // targets
    ]
)
```

### 创建代码片段

Swift 包管理器会在项目顶层的 `Snippets` 目录中查找代码示例，该目录与 `Package.swift` 文件和 `Sources` 目录位于同一层级。在项目的根目录下创建 `Snippets` 目录，然后在 `Snippets` 目录中创建一个包含代码片段的文件。

你的 Swift 包目录结构应该类似于下面这样：

```
YourProject
  ├── Package.swift
  ├── Snippets
  │   └── example-snippet.swift
  ├── Sources
  │   └── YourProject
  │       └── YourProject.swift
etc...
```

> Note: 代码片段是包级别的资源，位于包的“Sources”和“Tests”目录旁边的“Snippets”目录中。

下面的示例展示了 `Snippets/example-snippet.swift` 文件中的一个代码示例：

```swift
import Foundation

print("Hello")
```

代码片段可以导入本地包中定义的 target，以及包的直接依赖中的产品。每个代码片段都是独立的单元，无法访问其他代码片段文件中的代码。

每次构建项目时，Swift 包管理器都会编译所有代码片段；如果有代码片段无法编译，构建就会失败。

### 运行代码片段

你和你的库的使用者可以在命令行中使用 `swift run snippet-name` 运行代码片段，其中“snippet-name”对应 Snippets 目录中去掉“.swift”扩展名后的文件名。

使用以下命令运行前面名为 `example-snippet.swift` 的代码示例文件：

```bash
swift run example-snippet
```

### 嵌入代码片段

要在文章或符号参考页面中嵌入代码片段，请使用 `@Snippet` 指令。
```markdown
@Snippet(path: "example-snippet")
```

`path` 参数是从包顶层的“Snippets”目录到代码片段文件的相对路径，不带 `.swift` 扩展名。

如果你愿意，也可以指定从包的*根*目录开始的相对路径（即加上“Snippets/”前缀）。你还可以在“Snippets/”前缀之前加上包名（即 `Package.swift` 中定义的名称）。这两种前导路径组成部分都不是必需的，因为所有代码片段文件始终位于包的“Snippets”目录中。

> Earlier Versions:
> 在 Swift-DocC 6.2.1 之前，`@Snippet` 的路径需要同时包含包名部分和“Snippets”部分：
>
> ```markdown
> @Snippet(path: "my-package/Snippets/example-snippet")
> ```

代码片段引用会显示为位于其他段落之间的一个块。在上面的示例包中，`YourProject.md` 文件可能包含以下 Markdown：

```markdown
# ``YourProject``

Add a single sentence or sentence fragment, which DocC uses as the page’s abstract or summary.

## 概述

Add one or more paragraphs that introduce your content overview.

@Snippet(path: "example-snippet")
```

如果代码片段需要一些会分散读者对主要内容注意力的准备代码（比如导入或变量定义），你可以在代码片段中添加 `// snippet.hide` 和 `// snippet.show` 行，使两者之间的代码不显示在文档中。这些注释起到开关的作用，用于隐藏或显示代码片段中的内容。

```swift
print("Hello")

// snippet.hide

print("Hidden")

// snippet.show

print("Shown")
```

对于许可证页脚、测试代码或特殊的准备代码之类的内容，可以将代码片段中的这些部分隐藏起来。一般来说，这适用于那些你不希望读者拿来作为起点的内容。

### 预览内容

使用 [swift-docc-plugin](https://github.com/swiftlang/swift-docc-plugin) 预览包含代码片段的内容。要运行预览，请在终端中使用以下命令，并将 `YourTarget` 替换为包中要预览的 target：

```bash
swift package --disable-sandbox preview-documentation --target YourTarget
```

### 将代码片段切分后分散到内容中

将很长的代码片段直接放进文档，可能会形成一大段难以解析和理解的文字。你可以在代码片段中标注互不重叠的切片（slice），这样就能引用并嵌入示例代码中的切片部分。

在代码片段中标注切片的方式，与标注 `snippet.show` 和 `snippet.hide` 类似。你在注释中定义切片的标识，该切片一直延续到新的一行中出现下一个 `// snippet.end` 为止。选择标识符时，请使用 URL 兼容的路径字符。

例如，要开始一个 ID 为 `setup` 的切片，请在新的一行中添加以下注释。

```swift
// snippet.setup
```

然后使用以下注释结束 `setup` 切片：

```swift
// snippet.end
```

添加新的切片标识符会自动结束前一个切片。例如，下面两个代码示例实际上是等效的：

```swift
// snippet.setup
var item = MyObject.init()
// snippet.end

// snippet.configure
item.size = 3
// snippet.end
```

```swift
// snippet.setup
var item = MyObject.init()

// snippet.configure
item.size = 3
```

使用带有 `slice` 参数的 `@Snippet` 指令，即可将该切片作为示例代码嵌入文档。延续前面的代码片段示例，可以这样引用 `setup` 切片：

```markdown
@Snippet(path: "example-snippet", slice: "setup")
```

## Topics

### 指令

- ``Snippet``

<!-- Copyright (c) 2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->

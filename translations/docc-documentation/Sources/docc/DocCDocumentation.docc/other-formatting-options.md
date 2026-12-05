# 其他格式选项

通过加入特殊的页面元素，改善内容的呈现方式和结构。

## 概述

DocC 支持多种类型的元素，例如[表格](doc:adding-tables-of-data)、注释和旁注。

### 添加注释和其他旁注

在某些情况下，你可能想要引起读者的注意，以便提供额外的建议，或者提醒他们注意常见的错误或必要的配置。在这些情况下，请使用旁注。

DocC 支持以下类型的旁注：

> Note: 适用于部分用户的一般信息。

> Important: 重要信息，例如某项要求。

> Warning: 关键信息，例如可能造成的数据丢失或无法恢复的状态。

> Tip: 有用的信息，例如快捷方式、建议或提示。

> Experiment: 用于巩固学习目标，或鼓励开发者尝试你的框架中不同部分的指导性信息。

DocC 为旁注提供了两种可选的语法：一种使用 Markdown 的列表语法，另一种使用 Markdown 的块引用语法。

对于简短的单行旁注，这两种语法仅在第一个字符上有所不同——列表语法使用连字符（`-`）、星号（`*`）或加号（`+`），引用语法使用大于号（`>`）——后面跟一个空格、旁注的类型（不区分大小写）、一个冒号，以及旁注的格式化内容。下面这些示例都是等价的：

```md
- Note: Some information 
* Note: Some information 
+ Note: Some information 
> Note: Some information 
```

旁注的文本可以使用与其他文本相同的样式属性，也可以包含指向其他内容（包括符号）的链接。

> Tip: DocC 会自动将旁注内容的第一个单词首字母大写，除非该单词已经包含大写字母。

如果你想在旁注中包含多个段落的内容——或者包含列表、代码块或图片——那么这两种语法在如何扩展以涵盖这些段落、列表、代码块或图片方面有所不同：

- 对于列表项语法（以 `-`、`*` 或 `+` 为前缀），你需要将额外的段落以及其他类型的内容缩进到所在列表项的起始位置，使这些内容的第一个字符与旁注类型的第一个字母对齐。
- 对于块引用语法（以 `-`、`*` 或 `+` 为前缀），你需要在每一行——*包括*段落之间的空行以及其他类型的内容——的开头加上一个大于号（`>`）。

如果你愿意，当第一个段落也另起一行写在标签类型和冒号之后时，这两种多元素语法有时会更加清晰：

@TabNavigator {
    @Tab("First paragraph on the same line as the tag") {
        @Row {
            @Column {
                ```
                - Note: The first paragraph.
                 
                  The second paragraph.
                ```
            }
            @Column {
                ```
                > Note: The first paragraph.
                >                
                > The second paragraph.
                ```
            }
        }
    }
    @Tab("First paragraph on a new line") {
        @Row {
            @Column {
                ```
                - Note: 
                  The first paragraph.
                 
                  The second paragraph.
                ```
            }
            @Column {
                ```
                > Note: 
                > The first paragraph.
                >                
                > The second paragraph.
                ```
            }
        }
    }
}

> Tip: 
> 如果关于某个子主题你有很多信息要提供，可以考虑使用一个小节，而不是包含多个段落的旁注。这有助于文本的流畅性，也能让信息在页面上显得不那么厚重。

### 在文本中包含特殊字符

要转义一个或多个特殊字符，请在每个字符前加上反斜杠（`\`）。

例如，要在一行的开头显示一个星号（`*`），并防止 DocC 将其转换为项目符号列表项，请在它前面紧挨着放一个反斜杠。

```
\* Not a bulleted list item.
```

如果你使用单个（`*`）或两个（`**`）星号来分别应用斜体或粗体样式，可以对文本中包含的星号进行转义，这样 DocC 就不会提前结束该样式。

```
*Sloths require sustenance\* to perform activities.*

**Sloths require sustenance\*\* to perform activities.**
```

DocC 还支持转换十六进制代码和 HTML 实体。例如，使用十六进制代码 `\&#xa9;` 会被渲染为版权符号（&#xa9;）。

<!-- Copyright (c) 2023-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->

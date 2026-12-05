# 格式化文档内容

使用针对文本和列表的特殊格式与样式，改善内容的呈现效果。

## 概述

使用轻量级标记语言 [Markdown](https://daringfireball.net/projects/markdown/syntax) 为文档赋予结构和样式。DocC 包含一种自定义的 Markdown 方言，即文档标记（documentation markup），它扩展了 Markdown 的语法，加入了符号链接、改进的图片支持、术语列表和旁注等功能。

为了确保结构和样式的一致性，请在你编写的所有文档中使用 DocC 的文档标记。

### 添加页面标题和小节标题

要添加页面标题，请在你要使用的文本前加上一个井号（`#`）和一个空格。对于文章或 API 集合的页面标题，只能使用纯文本。

```markdown
# Getting Started with Sloths
```

> Important: 页面标题必须是文档文件中的第一行内容。页面标题之前可以有一个或多个空行。

对于着陆页的页面标题，请用一对双反引号（\`\`）将框架的模块名称括起来，以输入一个符号链接。

```markdown
# ``SlothCreator``
```

对于文档扩展文件，请用双反引号（\`\`）将符号的路径括起来，以输入一个符号链接。路径可以以框架的模块名称开头，也可以以模块中某个顶层符号的名称开头。

下面的示例展示了一个以框架模块名称开头的文档扩展链接：

```markdown
# ``SlothCreator/CareSchedule/Event``
```

下面的示例展示了一个指向同一符号、以顶层符号名称开头的文档扩展链接：

```markdown
# ``CareSchedule/Event``
```

为每个页面标题配上一个简短精炼的单句摘要，提供有关内容的更多信息。在页面标题正下方另起一个段落来添加摘要。

```markdown
# Getting Started with Sloths

Create a sloth and assign personality traits and abilities.
```

要为概述（Overview）或讨论（Discussion）部分添加标题，请使用两个井号（`##`）和一个空格，然后以纯文本形式写上其中一个词。

```markdown
## 概述
```

对于所有其他小节标题，请使用三个井号（`###`）和一个空格，然后以纯文本形式添加标题文本。

```markdown
### Create a Sloth
```

在框架着陆页、顶层页面、文章中使用这种小节标题；在需要提供更多细节的符号参考页面中，偶尔也可以使用。

### 以粗体、斜体和代码字体设置文本格式

DocC 提供了三种设置文档文本格式的方式。你可以应用粗体或斜体样式，也可以使用代码字体，它会以等宽字体渲染指定的文本。

要添加粗体样式，请用一对双星号（`**`）将文本括起来。你也可以使用双下划线（`__`）。

下面的示例为树懒的名字使用了粗体样式：

```markdown
**Super Sloth**: Likes to eat sticks.
__Silly Sloth__: Prefers twigs for breakfast.
```

使用斜体文本向读者介绍新的术语或替代术语。要添加斜体样式，请用一对单下划线（`_`）或单星号（`*`）将文本括起来。

下面的示例为 *metabolism* 和 *habitat* 这两个词使用了斜体：

```markdown
A sloth's _metabolism_ is highly dependent on its *habitat*.
```

使用代码字体可以在行内引用符号，或者加入简短的代码片段，比如类名或方法签名。要添加代码字体，请用一对反引号（\`）将文本括起来。

在下面的示例中，DocC 会以等宽字体渲染 *ice*、*fire*、*wind* 和 *lightning* 这几个词：

```markdown
If your sloth possesses one of the special powers: `ice`, `fire`,
`wind`, or `lightning`.
```

> Note: 要加入多行代码，请改用代码清单。有关更多信息，请参阅 <doc:formatting-your-documentation-content#添加代码清单>。

### 添加代码清单

DocC 支持代码清单（即围栏代码块）。借助代码清单，你可以超越符号参考页面中基本的声明部分，为框架的采用者提供更完整的代码示例。你可以在源代码中的符号文档、扩展文件、文章和教程中加入代码清单。

要创建代码清单，请另起一个段落并添加三个反引号（\`\`\`）。然后，紧跟在反引号后面，以小写形式添加编程语言的名称。添加一行或多行代码，然后换行，再添加三个反引号来结束代码清单：

    ```swift
    struct Sightseeing: Activity {
        func perform(with sloth: inout Sloth) -> Speed {
            sloth.energyLevel -= 10
            return .slow
        }
    }
    ```

> Important: 设置代码清单的格式时，请使用空格而不是制表符来缩进代码行，这样 DocC 在编译文档时才会保留缩进。

DocC 会根据你指定的编程语言应用正确的语法着色格式。对于上面的示例，DocC 会生成以下内容：

```swift
struct Sightseeing: Activity {
    func perform(with sloth: inout Sloth) -> Speed {
        sloth.energyLevel -= 10
        return .slow
    }
}
 ```

下表列出了可以指定的编程语言名称，用于为特定的代码清单启用语法高亮。每种语言可能有一个或多个别名。

| 名称        | 别名                                                   |
| ----------  | ------------------------------------------------------ |
| bash        | sh, zsh                                                |
| c           | h                                                      |
| cpp         | cc, c++, h++, hpp, hh, hxx, cxx                        |
| css         |                                                        |
| diff        | patch                                                  |
| http        | https                                                  |
| java        | jsp                                                    |
| javascript  | js, jsx, mjs, cjs                                      |
| json        |                                                        |
| llvm        |                                                        |
| markdown    | md, mkdown, mkd                                        |
| objective-c | mm, objc, obj-c, objectivec                            |
| perl        | pl, pm                                                 |
| php         |                                                        |
| python      | py, gyp, ipython                                       |
| ruby        | rb, gemspec, podspec, thor, irb                        |
| scss        |                                                        |
| shell       | console, shellsession                                  |
| swift       |                                                        |
| typescript  | ts, tsx, mts, cts                                      |
| xml         | html, xhtml, rss, atom, xjb, xsd, xsl, plist, wsf, svg |
| yaml        | yml                                                    |

### 添加项目符号列表、编号列表和术语列表

DocC 支持以下列表类型：

| 类型 | 用法 |
| ------------- | ------------------------------------------------------ |
| 项目符号列表 | 对可以按任意顺序出现的项目进行分组。 |
| 编号列表 | 描述按特定顺序发生的一系列事件。 |
| 术语列表 | 定义一系列术语与定义的配对。 |

> Important: 不要在列表项之间添加图片或代码清单。项目符号列表和编号列表必须包含两个或更多项目。

要创建项目符号列表，请在列表的每一项前加上一个星号（`*`）和一个空格。你也可以使用短横线（`-`）或加号（`+`）代替星号（`*`）；这些列表标记可以互换使用。

```markdown
* Ice
- Fire
* Wind
+ Lightning
```

要创建编号列表，请在列表的每一项前加上步骤的编号，然后是一个句点（`.`）和一个空格。

```markdown
1. Give the sloth some food.
2. Take the sloth for a walk.
3. Read the sloth a story.
4. Put the sloth to bed.
```

要创建术语列表，请在每个术语前加上一个短横线（`-`）、一个空格、`term` 关键字和另一个空格。然后在术语后面加上一个冒号（`:`）、一个空格和定义。

```markdown
- term Ice: Ice sloths thrive below freezing temperatures.
- term Fire: Fire sloths thrive at boiling temperatures.
- term Wind: Wind sloths thrive at soaring altitudes.
- term Lightning: Lightning sloths thrive in stormy climates.
```

列表项的文本（包括术语及其定义）可以使用与其他文本相同的样式属性，也可以包含指向其他内容（包括符号）的链接。

<!-- Copyright (c) 2021-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->

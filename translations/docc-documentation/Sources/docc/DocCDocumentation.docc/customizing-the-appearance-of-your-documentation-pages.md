# 自定义文档页面的外观

自定义文档网页的外观和风格。

## 概述

默认情况下，DocC 渲染生成的文档网页带有默认的视觉样式。如果你愿意，可以在文档目录的根目录中添加一个可选的 `theme-settings.json` 文件并写入一些配置，以此调整这种样式。这个文件用于自定义颜色和字体等各种内容。你甚至可以更改特定元素（比如按钮、代码清单和旁注）的显示方式。此外，你还可以在这个文件中配置网站的一些元数据，也可以用它来启用或停用某些默认的渲染行为。

如果你想了解 `theme-settings.json` 文件的全部功能，可以[在这里][1]查看它最新的 Open API 规范，其中记录了所有可以出现的有效设置。

现在，我们来看一些自定义文档外观的基本示例。

### 颜色

DocC 使用 [CSS 自定义属性][2]（CSS 变量）来定义渲染后文档的各个 HTML 元素中使用的各种颜色。`theme-settings.json` 的 `theme.color` 对象中的任何键值对，要么会更新渲染器中使用的某个现有颜色属性，要么会添加一个可以被现有属性引用的新颜色属性。

**示例**

举个简单的例子，下面的配置会将 CSS 属性的值改为 `--color-documentation-intro-fill: "rebeccapurple"`，从而把“documentation intro”元素的背景填充色更新为 `"rebeccapurple"`。

```json
{
  "theme": {
    "color": {
      "documentation-intro-fill": "rebeccapurple"
    }
  }
}
```

![背景色为紫色的 documentation intro 元素的屏幕截图](theme-screenshot-01.png)

**示例**

注意，可以使用任何有效的 CSS 颜色值。下面是一个更高级的示例，演示了如何将主背景填充色和导航颜色的深色与浅色专用版本，定义为同一绿色色相的不同亮度百分比。

```json
{
  "theme": {
    "color": {
      "hue-green": "120",
      "fill": {
        "dark": "hsl(var(--color-hue-green), 100%, 10%)",
        "light": "hsl(var(--color-hue-green), 100%, 90%)"
      },
      "fill-secondary": {
        "dark": "hsl(var(--color-hue-green), 100%, 20%)",
        "light": "hsl(var(--color-hue-green), 100%, 80%)"
      },
      "nav-solid-background": "var(--color-fill)"
    }
  }
}
```

![深色模式下绿色页面背景的屏幕截图](theme-screenshot-02.png)

![浅色模式下绿色页面背景的屏幕截图](theme-screenshot-03.png)

一般来说，DocC 提供的默认颜色属性遵循这样一种命名约定：“fill”颜色用于背景，“figure”颜色用于前景色，比如文本。注意，在 `theme-settings.json` 中定义的颜色会应用于文档包的所有页面。

> Tip:
> 要查看一个完全自定义的文档网站的更完整示例，可以参考 DocC 文档的[这个分支][3]，它使用了这个 [theme-settings.json 文件][4]。

### 字体

默认情况下，DocC 主要使用两种字体：一种用于代码字体中的等宽文本，另一种用于所有其他文本内容。借助 `theme-settings.json`，你可以按自己的意愿自定义这两者的 CSS `font-family` 列表。

**示例**

```json
{
  "theme": {
    "typography": {
      "html-font": "\"Comic Sans MS\", \"Comic Sans\", cursive",
      "html-font-mono": "\"Courier New\", Courier, monospace"
    }
  }
}
```

![使用自定义字体的文档页面的屏幕截图](theme-screenshot-04)

### 边框

你可能想修改的渲染器的另一个方面，是它为某些元素应用边框的方式。借助 `theme-settings.json`，你可以更改所有元素的默认边框圆角半径，也可以分别更新旁注、按钮、代码清单和教程步骤的边框样式。

**示例**

```json
{
  "theme": {
    "aside": {
      "border-radius": "6px",
      "border-style": "double",
      "border-width": "3px"
    },
    "border-radius": "0",
    "button": {
      "border-radius": "8px",
      "border-style": "solid",
      "border-width": "2px"
    },
    "code": {
      "border-radius": "2px",
      "border-style": "dashed",
      "border-width": "2px"
    },
    "tutorial-step": {
      "border-radius": "12px"
    }
  }
}
```

![按钮使用自定义边框的教程页面的屏幕截图](theme-screenshot-05.png)

![使用自定义边框的教程步骤的屏幕截图](theme-screenshot-06.png)

![代码清单和旁注使用自定义边框样式的文档页面的屏幕截图](theme-screenshot-07.png)

### 图标

你还可以使用 `theme-settings.json` 指定自定义图标，以替代 DocC 提供的默认图标。要覆盖某个图标，需要遵循以下几个基本步骤：

1. 找到与你想覆盖的图标对应的标识符。
2. 将该值作为 `id` 属性添加到新的 SVG 图标中。
3. 在 `theme-settings.json` 中，将指向新 SVG 图标的相对或绝对 URL 与该标识符关联起来。

> Note:
> 你可以在 `theme-settings.json` 的 Open API [规范][1]中找到每种有效图标类型的所有可能的标识符值。

你还可以在文档目录的根目录中添加一个可选的 `favicon.ico` 文件，为文档网站指定自定义的网站图标。

**示例**

举个简单的例子，下面演示如何将侧边栏中文章所用的图标更新为一个简单的方框：

1. 找到文章图标的标识符：`"article"`
2. 将 `id="article"` 属性添加到新的 SVG 图标 `simple-box.svg` 中
    ```svg
    <svg viewBox="0 0 14 14" xmlns="http://www.w3.org/2000/svg" id="article">
      <rect x="2" y="2" width="10" height="10" stroke="currentColor" fill="none"></rect>
    </svg>
    ```
3. 配置 `theme-settings.json`，映射新文章图标的 URL
    ```json
    {
      "theme": {
        "icons": {
          "article": "/images/simple-box.svg"
        }
      }
    }
    ```

![文章使用自定义图标的侧边栏的屏幕截图](theme-screenshot-08.png)

### 元数据

你可以在 `theme-settings.json` 中指定一些文本，用于所有网页的 HTML `<title>` 元素，以替代默认的“Documentation”文本。

**示例**

```json
{
  "meta": {
    "title": "Custom Title",
  }
}
```

使用这一配置后，本页面的标题会从“Customizing Your Documentation Appearance | Documentation”变为“Customizing Your Documentation Appearance | **Custom Title**”。

### 功能标志

有时可能会有各种实验性的 UI 功能，可以使用 `theme-settings.json` 启用或停用。

**示例**

如果你想停用右侧的 OnThisPageNav 导航，可以将 `features.docs.onThisPageNavigator.disable` 设为 `true`。

注意，其中一些标志将来可能会被移除，也可能会根据其他功能的需要添加新的标志。

```json
{
  "features": {
    "docs": {
      "quickNavigation": {
        "enable": true
      }, 
      "onThisPageNavigator": {
        "disable": true
      }
    }
  }
}
```

### 自定义特定页面的外观

除了可以通过 `theme-settings.json` 进行的自定义之外，Swift DocC 还提供了几个 <doc:Metadata> 指令，让你可以只自定义某一个特定的文章页面。

其中最值得注意的是：
- ``PageImage`` 让你可以设置页面的标题图片。
- ``PageColor`` 让你可以设置页面的强调色。

[1]: https://github.com/swiftlang/swift-docc/blob/main/Sources/SwiftDocC/SwiftDocC.docc/Resources/ThemeSettings.spec.json
[2]: https://drafts.csswg.org/css-variables/
[3]: https://mportiz08.github.io/swift-docc/documentation/docc
[4]: https://mportiz08.github.io/swift-docc/theme-settings.json

<!-- Copyright (c) 2022 Apple Inc and the Swift Project authors. All Rights Reserved. -->

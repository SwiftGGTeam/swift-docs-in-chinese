# ``docc/Intro``

在目录页面或教程页面的顶部显示一个介绍部分。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - title: 显示在介绍部分顶部的标题。（**必需**）

## 概述

你可以在使用 ``Tutorials`` 指令的每个目录页面顶部，以及使用 ``Tutorial`` 指令的每个教程页面顶部显示介绍部分。介绍是读者在这些页面上看到的第一样内容，因此它需要吸引读者阅读后面的内容。

目录页面上的介绍部分示例：

![屏幕截图，展示了目录页面上的介绍部分。](tutorial-intro-toc)

教程页面上的介绍部分示例：

![屏幕截图，展示了教程页面上的介绍部分。](tutorial-intro-tutorialpage)

使用 `Intro` 指令插入介绍部分。在 `title` 参数中指定显示在介绍部分顶部的标题。接着，提供一些引人入胜的文本。最后，添加一个 `Image` 作为该部分的背景，或者添加一个 `Video` 指令来显示介绍视频的链接。关于支持的媒体文件格式和命名约定，请参阅 ``Image`` 和 ``Video``。

```
@Tutorials(name: "SlothCreator") {
    @Intro(title: "Meet SlothCreator") {
        Create, catalog, and care for sloths using SlothCreator.
        Get started with SlothCreator by building the demo app _Slothy_.
        
        @Image(source: slothcreator-intro.png, alt: "An illustration of 3 iPhones in portrait mode, displaying the UI of finding, creating, and taking care of a sloth in Slothy — the sample app that you build in this collection of tutorials.")
    }
    
    ...
    
}
````

渲染时，DocC 会自动向介绍部分添加额外的元素。例如，在目录页面上，介绍部分会计算并显示完成该教程所有页面的总预计用时。这个值是将你在各个教程页面上提供的预计用时相加得出的。目录页面的介绍部分还包含一个 Get Started 按钮，可以将读者带到第一个教程页面。

### 包含的元素

介绍部分可以包含以下项目：

- term ``Image``: 用作背景的图片。（**可选**）
- term ``Video``: 用于观看介绍视频的链接。（**可选**）

### 容器元素

以下页面必须包含介绍部分：

- ``Tutorial``
- ``Tutorials``

## Topics

### 显示媒体

- ``Image``
- ``Video``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

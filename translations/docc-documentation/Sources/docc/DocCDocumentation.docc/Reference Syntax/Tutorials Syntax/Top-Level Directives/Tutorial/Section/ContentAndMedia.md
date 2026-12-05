# ``docc/ContentAndMedia``

在教程页面的小节中显示一个包含文本以及一张图片或一段视频的分组。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

在 ``Section`` 或 ``Stack`` 指令中使用 `ContentAndMedia` 指令，显示一个包含文本以及一张图片或一段视频的分组。将 `layout` 参数的值设为 `"horizontal"`。然后，提供一段或多段文本，后面接一个 ``Image`` 或 ``Video`` 指令。

```
@Tutorial(time: 30) {
    
    ...
    
    @Section(title: "Add a customization view") {
        @ContentAndMedia {
            Add the ability for users to customize sloths and select their powers.
            
            @Image(source: 01-creating-section2.png, alt: "An outline of a sloth surrounded by four power type icons. The power type icons are arranged in the following order, clockwise from the top: fire, wind, lightning, and ice.")
        }
            
        ...
 
    }
}
````

### 包含的元素

内容与媒体元素必须包含以下项目之一：

- term ``Image``: 要显示的图片。（**可选**）
- term ``Video``: 要显示的视频。（**可选**）

### 容器元素

以下项目可以包含内容与媒体元素：

- ``Section``
- ``Stack``

## Topics

### 显示媒体

- ``Image``
- ``Video``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

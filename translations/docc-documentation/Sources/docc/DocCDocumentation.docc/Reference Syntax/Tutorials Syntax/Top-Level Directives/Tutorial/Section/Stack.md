# ``docc/Stack``

在教程页面的小节中显示一组水平排列的分组，每个分组包含文本和媒体。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 Stack 指令，在教程页面的小节中水平排列一到三个由文本和媒体（图片或视频）组成的分组。

```
@Tutorial(time: 30) {
    
    ...
    
    @Section(title: "Add a customization view") {
        @ContentAndMedia {
            Add the ability for users to customize sloths and select their powers.
            
            @Image(source: 01-creating-section2.png, alt: "An outline of a sloth surrounded by four power type icons. The power type icons are arranged in the following order, clockwise from the top: fire, wind, lightning, and ice.")
        }
        
        @Stack {
            @ContentAndMedia {
                ...
            }

            @ContentAndMedia {            
                ...            
            }

            @ContentAndMedia {
                ...
            }
        
        }            
        ...
 
    }
}
````

单列 stack 示例：

![单列 stack 示例的屏幕截图。](tutorial-stack-1col)

两列 stack 示例：

![两列 stack 示例的屏幕截图。](tutorial-stack-2col)

三列 stack 示例：

![三列 stack 示例的屏幕截图。](tutorial-stack-3col)

### 包含的元素

stack 包含以下项目：

- term ``ContentAndMedia``: 包含文本以及一张图片或一段视频的分组。至少需要一个 `ContentAndMedia` 元素。（**可选**）

### 容器元素

以下项目可以包含 stack：

- ``Section``

## Topics

### 可选指令

- ``ContentAndMedia``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

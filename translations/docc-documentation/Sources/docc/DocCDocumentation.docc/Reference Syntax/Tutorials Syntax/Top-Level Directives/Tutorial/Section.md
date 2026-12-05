# ``docc/Section``

在教程页面上显示一组文本、图片和任务。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - title: 小节的名称。（**必需**）

## 概述

使用 `Section` 指令在教程页面上展示一个由文本、媒体（例如图片和视频）和任务组成的工作单元。一个教程页面必须包含一个或多个小节。

![屏幕截图，展示了教程页面上的一个小节。该小节包含文本、一张图片和编码步骤。](1)

使用 `title` 参数为小节提供名称。然后，使用 ``ContentAndMedia`` 指令添加文本和媒体，介绍读者需要完成的任务。该指令必须是小节中的第一个指令。你还可以选择插入一个 ``Stack`` 指令来显示更多文本和媒体。一个 stack 包含一到三个水平排列的 `ContentAndMedia` 指令。最后，添加一个 ``Steps`` 指令，插入一组供读者执行的任务。

```
@Tutorial(time: 30) {
    
    ...
    
    @Section(title: "Add a customization view") {
        @ContentAndMedia {
            Add the ability for users to customize sloths and select their powers.
            
            @Image(source: 01-creating-section2.png, alt: "An outline of a sloth surrounded by four power type icons. The power type icons are arranged in the following order, clockwise from the top: fire, wind, lightning, and ice.")
        }
        
        @Steps {
            @Step {
                Create a new SwiftUI View file named `CustomizedSlothView.swift`.
                
                @Code(name: "CustomizedSlothView.swift", file: 01-creating-code-02-01.swift) {
                    @Image(source: preview-01-creating-code-02-01.png, alt: "A screenshot as it would appear on iPhone, with the text, Hello, World!, centered in the middle of the display.")
                }
            }    
            
            @Step {
                
                ...
                
            }    
            
            ...
 
        }
    }
}
````

### 包含的元素

小节可以包含以下项目：

- term ``ContentAndMedia``: 包含文本以及一张图片或一段视频的分组。至少需要一个 `ContentAndMedia` 指令，并且它必须是小节中的第一个元素。（**可选**）
- term ``Stack``: 一组水平排列的、由文本和媒体组成的分组。（**可选**）
- term ``Steps``: 一组供读者执行的任务。（**可选**）

### 容器元素

以下页面可以包含小节：

- ``Tutorial``

## Topics

### 介绍小节

- ``ContentAndMedia``

### 显示任务

- ``Steps``

### 排列内容和媒体

- ``Stack``

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->

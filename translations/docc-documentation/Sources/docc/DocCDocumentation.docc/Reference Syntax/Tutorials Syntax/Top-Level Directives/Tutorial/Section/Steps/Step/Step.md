# ``docc/Step``

定义读者在教程页面上的一组步骤中执行的单个任务。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 `Step` 指令，定义读者在教程页面上的一组步骤中执行的单个任务。提供说明要做什么的文本，并提供用来演示该步骤的代码清单、图片或视频。

![教程页面上某个步骤的屏幕截图。该步骤包含说明文本和对应的图片。](2-a)

    @Tutorial(time: 30) {
        @Intro(title: "Creating Custom Sloths") {
            
            ...

        }
        
        @Section(title: "Create a new folder and add SlothCreator") {
            @ContentAndMedia {
                
                ...
                
            }
            
            @Steps {
                @Step {
                    Create the folder.
                    
                    @Image(source: placeholder-image, alt: "A screenshot using the `mkdir` command to create a folder to place SlothCreator in.")
                }
                
                ...
                                
            }
        }
    }

- Tip: 不要给步骤编号。渲染后的文档会自动为步骤编号。

### 为步骤设置上下文

要为步骤提供额外的上下文，可以在步骤之前或之后添加文本。

![教程页面上某个步骤的屏幕截图。该步骤前面有一段设置上下文的文本。](2-b)

    The following steps display your customized sloth view in the preview.

    @Step {
        Add the `sloth` parameter to initialize the `CustomizedSlothView` in the preview provider, and pass a new `Sloth` instance for the value.
        
        @Code(name: "CustomizedSlothView.swift", file: 01-creating-code-02-07.swift) {
            @Image(source: preview-01-creating-code-02-07.png, alt: "A portrait of a generic sloth displayed in the center of the canvas.")
        }
    }

### 包含的元素

步骤包含以下项目之一：

- term ``Code``: 读者进行到该步骤时看到的代码清单，以及可选的预期结果预览。（**可选**）
- term ``Image``: 读者进行到该步骤时看到的图片。（**可选**）
- term ``Video``: 读者进行到该步骤时看到的视频。（**可选**）

### 容器元素

以下项目可以包含步骤：

- ``Steps``

## Topics

### 显示代码

- ``Code``

### 显示媒体

- ``Image``
- ``Video``

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->

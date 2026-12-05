# ``docc/Chapter``

在目录页面上将相关的教程页面组织成一个章节。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - name: 章节的名称。（**必需**）

## 概述

章节显示在目录页面上，在读者逐步学习你的教程内容时，帮助他们了解所处的上下文，并获得成就感。

![屏幕截图，展示了目录页面上的一个章节。](tutorial-chapter)

使用 `Chapter` 指令将相关的教程页面组织成分组。对于每个章节，使用 `name` 参数指定章节名称，并提供一些描述性文本。然后，为每个章节包含的教程页面插入 ``TutorialReference`` 指令。你还可以选择使用 ``Image`` 指令显示用于说明章节内容的图片。

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Chapter(name: "SlothCreator Essentials") {
        @Image(source: chapter1-slothcreatorEssentials, alt: "A wireframe of an app interface that has an outline of a sloth and four buttons below the sloth. The buttons display the following symbols, from left to right: snowflake, fire, wind, and lightning.")
        
        Create custom sloths and edit their attributes and powers using SlothCreator.
        
        @TutorialReference(tutorial: "doc:Creating-Custom-Sloths")
    }

    ...
    
}
````

### 将相关章节分组

如果你需要在目录页面上再增加一层组织结构，可以使用 ``Volume`` 指令将相关章节组织成卷。

```
@Tutorials(name: "SlothCreator") {
    @Intro(title: "Meet SlothCreator") {
        
        ...
    }
    
    @Volume(name: "Getting Started") {
        Building sloths, caring for them, and interacting with them.
        
        @Chapter(name: "SlothCreator Essentials") {
            ...
        }
        
        @Chapter(name: "Basic Sloth Care") {
            ...
        }
        
        @Chapter(name: "Basic Sloth Interaction") {
            ...
        }
    }
    
    @Volume(name: "Climbing Higher") {
        Taking your sloths to the next level.
        
        @Chapter(name: "Powering Up") {
            ...
        }
    
        ...
    }
    
   ...
}
````

### 包含的元素

章节可以包含以下项目：

- term ``Image``: 一张代表章节内容的图片。（**可选**）
- term ``TutorialReference``: 对某个教程页面的引用。一个章节必须至少包含一个教程页面引用。（**可选**）

### 容器元素

以下项目可以包含章节：

* ``Tutorials``
* ``Volume``

## Topics

### 引用教程

- ``TutorialReference``

### 显示图片

- ``Image``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

# ``docc/Volume``

在教程目录页面上将相关章节组织成一卷。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - name: 卷的名称。（**必需**）

## 概述

如果你需要在目录页面上增加第二层组织结构，可以使用 `Volume` 指令将相关章节组织成卷。对于每一卷，使用 `name` 参数指定卷名，并提供一些描述性文本。然后，为每卷包含的章节插入 ``Chapter`` 指令。你还可以选择使用 ``Image`` 指令为卷显示一张图片。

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

卷可以包含以下项目：

- term ``Chapter``: 包含一个或多个教程页面的章节。一卷必须至少包含一个章节。（**可选**）
- term ``Image``: 代表该卷内容的图片。（**可选**）

### 容器元素

以下页面可以包含卷：

* ``Tutorials``

## Topics

### 引用章节

- ``Chapter``

### 显示图片

- ``Image``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

# ``docc/TutorialReference``

在目录页面上的章节中添加一个指向单个教程页面的链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - tutorial: 指向教程页面的链接，格式为 *`<doc:[TutorialPageFileName]>`*。例如 *`<doc:Creating-Custom-Sloths>`*。（**必需**）

## 概述

在目录页面的章节中使用 `TutorialReference` 指令，链接到特定的教程页面。每个章节包含一个 `TutorialReference`。对于每个引用，使用 `tutorial` 参数按名称引用页面，名称前加上 doc: 前缀。

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Chapter(name: "SlothCreator Essentials") {
        @Image(source: chapter1-slothcreatorEssentials.png, alt: "A wireframe of an app interface that has an outline of a sloth and four buttons below the sloth. The buttons display the following symbols, from left to right: snowflake, fire, wind, and lightning.")
        
        Create custom sloths and edit their attributes and powers using SlothCreator.
        
        @TutorialReference(tutorial: "doc:Creating-Custom-Sloths")
    }

    ...
    
}
````

### 容器元素

以下项目可以包含教程页面引用：

* ``Chapter``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

# ``docc/Forums``

在教程目录页面的资源部分显示一组论坛链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - destination: 指向相关论坛页面的 URL。（**必需**）

## 概述

使用 `Forums` 指令，在教程目录页面底部的资源部分添加指向相关论坛的链接。

DocC 会将你在 `destination` 参数中指定的 URL 渲染为论坛部分底部的“View forums”链接。在该指令中添加描述性文本，也可以选择使用标准 Markdown 语法，提供指向一个或多个具体论坛的链接。

单个“View forums”链接：

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Forums(destination: "https://www.example.com/sloth-forums/") {
            Get support for your sloths and connect with others.
        }
    }
}
````

一个“View forums”链接，外加若干具体的论坛链接：

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Forums(destination: "https://www.example.com/sloth-forums/") {
            Get support for your sloths and connect with others.

            - [SlothCreator Help: Get Assistance with Sloth Development.](https://www.example.com/sloth-forums/help/)
            - [Sloth Talk: Meet Others Who Like Sloths Too](https://www.example.com/sloth-forums/speedy/)
        }
    }
}
````

你可以将论坛链接与其他类型的资源放在一起，比如 ``Documentation``、``Downloads``、``SampleCode`` 和 ``Videos``。

### 容器元素

以下项目可以包含论坛资源：

* ``Resources``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

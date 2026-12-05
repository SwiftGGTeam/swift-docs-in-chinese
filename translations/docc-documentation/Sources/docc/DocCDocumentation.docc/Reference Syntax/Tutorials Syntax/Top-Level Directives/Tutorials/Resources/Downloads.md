# ``docc/Downloads``

在教程目录页面的资源部分显示一组相关的下载链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - destination: 指向相关下载页面的 URL。（**必需**）

## 概述

使用 `Downloads` 指令，在教程目录页面底部的资源部分添加指向相关下载内容的链接。

DocC 会将你在 `destination` 参数中指定的 URL 渲染为下载部分底部的“View downloads”链接。在该指令中添加描述性文本，也可以选择使用标准 Markdown 语法，提供指向一个或多个具体下载内容或下载页面的链接。

单个“View downloads”链接：

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Downloads(destination: "https://www.example.com/sloth-downloads/") {
            Download resources that make sloth development even more fun.
        }

    }

}
````

一个“View downloads”链接，外加若干具体的下载链接：

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Downloads(destination: "https://www.example.com/sloth-downloads/") {
            Download resources that make sloth development even more fun.

            - [Sloth Wallpaper](https://www.example.com/sloth-downloads/wallpaper/)
            - [Sloth Coloring Pages](https://www.example.com/sloth-downloads/coloring/)
            - [Sloth Apps](https://www.example.com/sloth-downloads/apps/)
        }

    }

}
````

你可以将下载内容与其他类型的资源放在一起，比如 ``Documentation``、``Forums``、``SampleCode`` 和 ``Videos``。

### 容器元素

以下项目可以包含下载资源：

* ``Resources``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

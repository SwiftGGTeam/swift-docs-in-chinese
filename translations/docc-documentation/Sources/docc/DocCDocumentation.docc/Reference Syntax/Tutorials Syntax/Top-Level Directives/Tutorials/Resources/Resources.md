# ``Resources``

显示一组指向相关资源的链接，比如下载内容、示例代码和视频。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 `Resources` 指令，在教程目录页面底部加入一个资源部分。这个可选的部分可以提供指向有用材料的链接，供读者继续学习。为该部分顶部提供一些文本，然后为你想共享的资源类型添加相应的指令（例如 ``Documentation``、``Downloads``、``Forums``、``SampleCode`` 和 ``Videos``）。

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Videos(destination: "https://www.example.com/sloth-videos/") {
            Watch cute videos of sloths climbing, eating, and sleeping.

            - [Treetop Breakfast](https://www.example.com/sloth-videos/breakfast/)
            - [Slow Ascent](https://www.example.com/sloth-videos/climb/)
            - [Rest Time](https://www.example.com/sloth-videos/snoozing/)
        }

        @Downloads(destination: "https://www.example.com/images/sloth-wallpaper/") {
            Download the cutest sloth wallpaper for your iPhone, iPad, or Mac.
        }
    }
}
````

### 包含的元素

资源部分可以包含以下项目：

- term ``Documentation``: 显示一个或多个指向相关文档的链接。（**可选**）
- term ``Downloads``: 显示一个或多个指向相关下载内容的链接。（**可选**）
- term ``Forums``: 显示一个或多个指向相关论坛的链接。（**可选**）
- term ``SampleCode``: 显示一个或多个指向相关示例代码的链接。（**可选**）
- term ``Videos``: 显示一个或多个指向相关视频的链接。（**可选**）

### 容器元素

以下页面可以包含资源部分：

* ``Tutorials``

## Topics

### 显示资源

- ``Documentation``
- ``Downloads``
- ``Forums``
- ``SampleCode``
- ``Videos``

<!-- Copyright (c) 2021-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->

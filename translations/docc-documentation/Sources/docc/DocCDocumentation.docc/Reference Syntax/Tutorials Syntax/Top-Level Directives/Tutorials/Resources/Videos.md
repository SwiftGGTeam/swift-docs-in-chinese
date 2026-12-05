# ``docc/Videos``

在教程目录页面的资源部分显示一组视频链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - destination: 指向相关视频页面的 URL。（**必需**）

## 概述

使用 `Videos` 指令，在教程目录页面底部的资源部分添加指向相关视频的链接。

DocC 会将你在 `destination` 参数中指定的 URL 渲染为示例代码部分底部的“Watch videos”链接。在该指令中添加描述性文本，也可以选择使用标准 Markdown 语法，提供指向一个或多个具体视频的链接。


单个“Watch videos”链接：

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Videos(destination: "https://www.example.com/sloth-videos/") {
            Watch cute videos of sloths climbing, eating, and sleeping.
        }
    }
}
````

一个“Watch videos”链接，外加若干具体的视频链接：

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
    }
}
````

你可以将视频链接与其他类型的资源放在一起，比如 ``Documentation``、``Downloads``、``Forums`` 和 ``SampleCode``。

### 容器元素

以下项目可以包含视频资源：

* ``Resources``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

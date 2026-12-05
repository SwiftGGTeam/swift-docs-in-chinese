# ``docc/SampleCode``

在教程目录页面的资源部分显示一组示例代码链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - destination: 指向相关示例代码页面的 URL。（**必需**）

## 概述

使用 `SampleCode` 指令，在教程目录页面底部的资源部分添加指向相关示例代码的链接。

DocC 会将你在 `destination` 参数中指定的 URL 渲染为示例代码部分底部的“View more”链接。在该指令中添加描述性文本，并使用标准 Markdown 语法提供指向一个或多个具体示例代码页面的链接。指令中至少需要一个具体的示例代码链接。

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @SampleCode(destination: "https://www.example.com/sloth-code/") {
            Download and explore sample code projects to get to know SlothCreator.

            - [SlothyRoad: Building a Fun, Yet Slow Game](https://www.example.com/sloth-code/slothyroad/)
            - [SpeedySloth: Designing a Faster, More Powerful Sloth](https://www.example.com/sloth-code/speedy/)
            - [SmoothSloth: Adding a Smooth and Glossy Coat to Your Sloth](https://www.example.com/sloth-code/smooth/)
        }
    }
}
````

你可以将示例代码链接与其他类型的资源放在一起，比如 ``Documentation``、``Downloads``、``Forums`` 和 ``Videos``。

### 容器元素

以下项目可以包含示例代码资源：

* ``Resources``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->

# ``docc/Documentation``

在教程目录页面的资源部分显示一组文档链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - destination: 指向相关文档页面的 URL。（**必需**）

## 概述

使用 `Documentation` 指令，在教程目录页面底部的资源部分添加指向相关文档的链接。

DocC 会将你在 `destination` 参数中指定的 URL 渲染为文档部分底部的“View more”链接。在该指令中添加描述性文本，并使用标准 Markdown 语法提供指向一个或多个具体文档页面的链接。指令中至少需要一个具体的文档链接。

```
@Tutorials(name: "SlothCreator") {
    
    ...
    
    @Resources {
        Explore more resources for learning about sloths.

        @Documentation(destination: "https://www.example.com/sloth-docs/") {
            Browse and search sloth-related documentation.

            - [SlothCreator API](https://www.example.com/sloth-docs/slothcreator/)
            - [Sloth Technical Specification](https://www.example.com/sloth-docs/sloth-spec/)
        }

    }

}
````

你可以将文档与其他类型的资源放在一起，比如 ``Downloads``、``Forums``、``SampleCode`` 和 ``Videos``。

### 容器元素

以下项目可以包含文档资源：

* ``Resources``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
